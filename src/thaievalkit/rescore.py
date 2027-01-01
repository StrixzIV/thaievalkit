"""Human-verified rescoring (v0.2) — fold the extraction stress-set readings into scoring.

Reads the sweep (`results/raw/**`) and the verified stress-set worksheet
(`results/stress_set/worksheet.csv`, columns `item_id, benchmark, raw_output,
gold_option_text, proposed_answer_string, corrected_answer_string, verify(y/n)`),
joins on `(item_id, raw_output)` — the verifier's `row_key` — and recomputes accuracy
with the human reading folded in.

Definitions (all per (model, config, benchmark)):

* ``accuracy_strict``               — the current `scores.csv` number (parse_ok=False = wrong)
* ``accuracy_verified_single``      — unparsed rows whose human reading names exactly one
                                      valid option count correct iff that index == gold_index;
                                      multi and blank stay wrong.  (headline verified reading)
* ``accuracy_verified_multi_gold``  — sensitivity: a multi list is correct iff gold_index is
                                      in the list
* ``strict_parser_loss``            — unparsed rows and single / multi / blank breakdown, and
                                      the points gained by the verified_single reading

The §10 stack (deltas, ranking, variance, variance floor) is re-run on the verified
reading and written to `verified_*` files next to the originals.
"""

from __future__ import annotations

import csv
import dataclasses
import json
from collections import defaultdict
from pathlib import Path

from .analyze import (
    _write_csv,
    compute_deltas,
    compute_ranking,
    compute_variance,
    compute_variance_floor,
    render_variance_floor_md,
)
from .config import load_configs_by_id
from .runner import scan_results

# canonical symbol -> presented-order position (0-based), across all four alphabets.
# The reviewer records the canonical Thai letters (ก ข ค ง จ) but A-E / ๑-๕ / 1-5 occur too.
SYMBOL_ALPHABETS: dict[str, tuple[str, ...]] = {
    "latin_upper": ("A", "B", "C", "D", "E"),
    "thai_letters": ("ก", "ข", "ค", "ง", "จ"),
    "thai_digits": ("๑", "๒", "๓", "๔", "๕"),
    "arabic_digits": ("1", "2", "3", "4", "5"),
}
SYMBOL_TO_INDEX: dict[str, int] = {
    sym: i for alphabet in SYMBOL_ALPHABETS.values() for i, sym in enumerate(alphabet)
}
DIGIT_SYMBOL_FAMILIES = {"thai_digits", "arabic_digits"}
CONFIG_FAMILIES = ("thinking", "digit_symbols", "other")


# --- the symbol map -----------------------------------------------------------------------


def parse_corrected(value: str) -> list[int]:
    """`corrected_answer_string` -> sorted presented-order option indices.

    "" (blank) -> [] (the human said the text names no valid option);
    "ข" -> [1]; "A,B,D" -> [0, 1, 3].  Unknown symbols raise — the worksheet is frozen.
    """
    s = (value or "").strip()
    if not s:
        return []
    out: set[int] = set()
    for tok in s.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if tok not in SYMBOL_TO_INDEX:
            raise ValueError(f"unknown corrected symbol {tok!r} in {value!r}")
        out.add(SYMBOL_TO_INDEX[tok])
    return sorted(out)


def load_worksheet(path: str | Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def verified_map(worksheet_rows: list[dict]) -> dict[tuple[str, str], dict]:
    """(item_id, raw_output) -> {"verify", "corrected", "indices"}.

    Asserts that every worksheet row sharing a row_key carries the same verdict (the
    verifier keys state by row_key, so this must hold).
    """
    out: dict[tuple[str, str], dict] = {}
    for r in worksheet_rows:
        key = (r["item_id"], r["raw_output"])
        rec = {
            "verify": (r.get("verify(y/n)") or "").strip(),
            "corrected": (r.get("corrected_answer_string") or "").strip(),
            "indices": parse_corrected(r.get("corrected_answer_string", "")),
        }
        if key in out and out[key] != rec:
            raise AssertionError(f"conflicting verdicts for row key {key!r}: {out[key]} vs {rec}")
        out[key] = rec
    return out


# --- the join -----------------------------------------------------------------------------


def join_stats(records: list, worksheet_rows: list[dict],
               vmap: dict[tuple[str, str], dict]) -> dict:
    """Count the worksheet <-> sweep join; asserts that every unparsed row is covered.

    The worksheet contains EVERY `parse_ok=False` sweep row (plus the 20 stratified parsed
    anchors), and a verdict is keyed by `(item_id, raw_output)`.  So:
      * distinct unparsed sweep rows covered == n_unparsed_sweep (asserted);
      * a verdict also matches *parsed* sweep rows that share the same key (same raw text
        in another config) — they are already parsed, so scoring is left to `parse_ok`;
      * summing the per-worksheet-row expansion instead gives a multiset count
        (`n_unparsed_expanded_pairs`) that counts a sweep row once per worksheet row
        sharing its key — it is NOT the number of covered rows.
    """
    n_unparsed = sum(1 for r in records if not r.parse_ok)
    covered_unparsed = 0
    for r in records:
        if not r.parse_ok and (r.item_id, r.raw_output) in vmap:
            covered_unparsed += 1
    if covered_unparsed != n_unparsed:
        raise AssertionError(
            f"worksheet covers {covered_unparsed} of {n_unparsed} unparsed sweep rows"
        )

    unparsed_per_key: dict[tuple[str, str], int] = defaultdict(int)
    for r in records:
        if not r.parse_ok:
            unparsed_per_key[(r.item_id, r.raw_output)] += 1
    expanded_pairs = sum(unparsed_per_key[(w["item_id"], w["raw_output"])]
                         for w in worksheet_rows)
    covered_all = sum(1 for r in records if (r.item_id, r.raw_output) in vmap)
    return {
        "worksheet_rows": len(worksheet_rows),
        "worksheet_keys": len(vmap),
        "n_unparsed_sweep": n_unparsed,
        "n_unparsed_covered": covered_unparsed,
        "n_unparsed_expanded_pairs": expanded_pairs,
        "n_covered_all_rows": covered_all,
    }


def _config_family(cfg) -> str:
    if cfg is None:
        return "other"
    if cfg.thinking == "on_th":
        return "thinking"
    if cfg.option_symbols in DIGIT_SYMBOL_FAMILIES:
        return "digit_symbols"
    return "other"


# --- rescoring ----------------------------------------------------------------------------


def _score_rows(records, vmap):
    """Attach the verified-reading flags to every sweep row."""
    scored = []
    for r in records:
        info = vmap.get((r.item_id, r.raw_output))
        unparsed = not r.parse_ok
        idx = info["indices"] if (info is not None and unparsed) else []
        kind = None
        if unparsed:
            kind = "blank" if not idx else ("single" if len(idx) == 1 else "multi")
        single_ok = unparsed and kind == "single" and idx[0] == r.gold_index
        multi_gold_ok = unparsed and kind == "multi" and r.gold_index in idx
        scored.append({
            "row": r,
            "unparsed": unparsed,
            "kind": kind,
            "strict_correct": bool(r.correct),
            "single_correct": single_ok,
            "multi_gold_correct": multi_gold_ok,
            "verified_single_correct": bool(r.correct) or single_ok,
            "verified_multi_correct": bool(r.correct) or single_ok or multi_gold_ok,
        })
    return scored


def rescore(results_dir: str | Path = "results",
            worksheet: str | Path | None = None,
            out_dir: str | Path | None = None,
            subsets_dir: str | Path = "data/subsets",
            log=print) -> dict:
    """Run the v0.2 verified rescoring and write `results/summary/verified_*`."""
    results_dir = Path(results_dir)
    out_dir = Path(out_dir) if out_dir else results_dir / "summary"
    out_dir.mkdir(parents=True, exist_ok=True)
    ws_path = Path(worksheet) if worksheet else results_dir / "stress_set" / "worksheet.csv"
    if not ws_path.exists():
        raise FileNotFoundError(f"no verified worksheet at {ws_path}")

    records = scan_results(results_dir)
    if not records:
        raise ValueError(f"no results found under {results_dir / 'raw'}")
    ws_rows = load_worksheet(ws_path)
    vmap = verified_map(ws_rows)
    stats = join_stats(records, ws_rows, vmap)
    log(f"[rescore] worksheet {stats['worksheet_rows']} rows / {stats['worksheet_keys']} keys · "
        f"unparsed sweep rows {stats['n_unparsed_covered']}/{stats['n_unparsed_sweep']} covered · "
        f"expanded pairs {stats['n_unparsed_expanded_pairs']} · "
        f"rows sharing a key {stats['n_covered_all_rows']}")

    scored = _score_rows(records, vmap)
    configs = load_configs_by_id()

    # ---- verified_scores.csv (per model, config, benchmark) ----------------------------
    groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for s in scored:
        r = s["row"]
        groups[(r.model_id, r.config_id, r.benchmark)].append(s)

    scores_rows: list[dict] = []
    for (model, config, benchmark), members in sorted(groups.items()):
        n = len(members)
        strict = sum(1 for m in members if m["strict_correct"]) / n
        vsingle = sum(1 for m in members if m["verified_single_correct"]) / n
        vmulti = sum(1 for m in members if m["verified_multi_correct"]) / n
        unp = [m for m in members if m["unparsed"]]
        single = [m for m in unp if m["kind"] == "single"]
        multi = [m for m in unp if m["kind"] == "multi"]
        blank = [m for m in unp if m["kind"] == "blank"]
        scores_rows.append({
            "model": model,
            "config": config,
            "benchmark": benchmark,
            "n": n,
            "accuracy_strict": round(strict, 6),
            "accuracy_verified_single": round(vsingle, 6),
            "accuracy_verified_multi_gold": round(vmulti, 6),
            "n_unparsed": len(unp),
            "n_single": len(single),
            "n_multi": len(multi),
            "n_blank": len(blank),
            "n_single_correct": sum(1 for m in single if m["single_correct"]),
            "n_multi_gold_correct": sum(1 for m in multi if m["multi_gold_correct"]),
            "strict_parser_loss_points": round((vsingle - strict) * 100, 2),
        })
    _write_csv(out_dir / "verified_scores.csv", scores_rows, [
        "model", "config", "benchmark", "n", "accuracy_strict",
        "accuracy_verified_single", "accuracy_verified_multi_gold", "n_unparsed",
        "n_single", "n_multi", "n_blank", "n_single_correct", "n_multi_gold_correct",
        "strict_parser_loss_points",
    ])

    # ---- verified_effect.csv (per benchmark + overall) ---------------------------------
    def effect_row(label: str, members: list[dict]) -> dict:
        n = len(members)
        unp = [m for m in members if m["unparsed"]]
        single = [m for m in unp if m["kind"] == "single"]
        multi = [m for m in unp if m["kind"] == "multi"]
        blank = [m for m in unp if m["kind"] == "blank"]
        strict = sum(1 for m in members if m["strict_correct"]) / n
        vsingle = sum(1 for m in members if m["verified_single_correct"]) / n
        vmulti = sum(1 for m in members if m["verified_multi_correct"]) / n
        return {
            "label": label,
            "n": n,
            "n_unparsed": len(unp),
            "n_single": len(single),
            "n_multi": len(multi),
            "n_blank": len(blank),
            "n_single_correct": sum(1 for m in single if m["single_correct"]),
            "n_multi_gold_correct": sum(1 for m in multi if m["multi_gold_correct"]),
            "accuracy_strict": round(strict, 6),
            "accuracy_verified_single": round(vsingle, 6),
            "accuracy_verified_multi_gold": round(vmulti, 6),
            "strict_parser_loss_points": round((vsingle - strict) * 100, 2),
        }

    bench_names = sorted({s["row"].benchmark for s in scored})
    effect_rows = [effect_row(b, [s for s in scored if s["row"].benchmark == b])
                   for b in bench_names]
    effect_rows.append(effect_row("ALL", scored))
    _write_csv(out_dir / "verified_effect.csv", effect_rows, [
        "label", "n", "n_unparsed", "n_single", "n_multi", "n_blank", "n_single_correct",
        "n_multi_gold_correct", "accuracy_strict", "accuracy_verified_single",
        "accuracy_verified_multi_gold", "strict_parser_loss_points",
    ])

    # ---- error_taxonomy.csv (buckets x benchmark x config) ------------------------------
    taxonomy: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for s in scored:
        if s["unparsed"]:
            taxonomy[(s["row"].benchmark, s["row"].config_id)].append(s)
    tax_rows = []
    for (benchmark, config), members in sorted(taxonomy.items()):
        n = len(members)
        single = sum(1 for m in members if m["kind"] == "single")
        multi = sum(1 for m in members if m["kind"] == "multi")
        blank = sum(1 for m in members if m["kind"] == "blank")
        tax_rows.append({
            "benchmark": benchmark,
            "config": config,
            "family": _config_family(configs.get(config)),
            "n_unparsed": n,
            "single": single,
            "multi": multi,
            "blank": blank,
            "single_share": round(single / n, 6),
            "multi_share": round(multi / n, 6),
            "blank_share": round(blank / n, 6),
        })
    _write_csv(out_dir / "error_taxonomy.csv", tax_rows, [
        "benchmark", "config", "family", "n_unparsed", "single", "multi", "blank",
        "single_share", "multi_share", "blank_share",
    ])

    # ---- re-run the §10 stack on the verified (single) reading -------------------------
    verified_records = [
        dataclasses.replace(s["row"], correct=s["verified_single_correct"]) for s in scored
    ]
    deltas = compute_deltas(verified_records)
    ranking = compute_ranking(verified_records)
    variance = compute_variance(verified_records)
    floor = compute_variance_floor(verified_records)
    _write_csv(out_dir / "verified_deltas.csv", deltas, [
        "model", "benchmark", "n_configs", "acc_min", "acc_max", "delta_range",
        "argmin_config", "argmax_config",
    ])
    (out_dir / "verified_ranking.json").write_text(
        json.dumps(ranking, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "verified_variance.json").write_text(
        json.dumps(variance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "verified_variance_floor.md").write_text(
        render_variance_floor_md(floor), encoding="utf-8")
    (out_dir / "verified_variance_floor.json").write_text(
        json.dumps(floor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    log(f"[rescore] wrote verified_scores.csv ({len(scores_rows)} cells), verified_effect.csv, "
        f"error_taxonomy.csv ({len(tax_rows)} rows), verified_deltas/ranking/variance/floor")
    return {
        "join": stats,
        "scores": scores_rows,
        "effect": effect_rows,
        "taxonomy": tax_rows,
        "deltas": deltas,
        "ranking": ranking,
        "variance": variance,
        "floor": floor,
    }
