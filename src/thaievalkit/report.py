"""Report writers: REPORT.md, PROTOCOL.md, and CSV helpers (§7, §10, §11)."""

from __future__ import annotations

import json
from pathlib import Path

from .analyze import analyze, render_variance_floor_md
from .config import PROMPT_VERSION, load_configs_by_id, load_labels
from .prompts import ANSWER_FORMATS, INSTRUCTIONS, THINKING_SUFFIX
from .runner import load_manifest, scan_results


def _table(headers: list[str], rows: list[list]) -> str:
    def fmt(v):
        if v is None:
            return "–"
        if isinstance(v, float):
            return f"{v:.4f}"
        return str(v)

    out = ["| " + " | ".join(headers) + " |",
           "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(fmt(v) for v in r) + " |")
    return "\n".join(out)


def write_protocol(path: str | Path) -> Path:
    """PROTOCOL.md — generated verbatim from the §7 prompt template."""
    p = Path(path)
    md = f"""# ThaiEvalKit PROTOCOL.md

Generated from `src/thaievalkit/prompts.py` — `PROMPT_VERSION = {PROMPT_VERSION}`.

## Prompt template

```
{{instruction}}\\n\\n{{context_block}}{{question}}\\n\\n{{options_block}}\\n\\n{{answer_format}}
```

* `instruction` (instruction language `th`): {INSTRUCTIONS['th']}
* `instruction` (instruction language `en`): {INSTRUCTIONS['en']}
* `context_block` (only if the item has context): `{{context}}\\n\\n`
* `options_block`: one line per option — `{{symbol}}. {{option_text}}`
  * e.g. `A. ...`, `ก. ...`, `๑. ...`, `1. ...`
* `answer_format`:
  * th: {ANSWER_FORMATS['th']}
  * en: {ANSWER_FORMATS['en']}

## Thinking mode (`thinking=on_th`)

Appends the following to `answer_format` and raises `max_new_tokens` to 768
(all other configs: 32):

```
{THINKING_SUFFIX}
```

## Few-shot (`shots=5`)

ThaiExam only (per-exam `train` split, 5 examples). Shots are prepended as rendered
examples under the same symbol set and numeral script, each with its answer as a bare
symbol. All other benchmarks fall back to 0-shot and the cell is tagged
`shots_applied: 0`.

## Message format

`messages = [{{"role": "user", "content": prompt}}]`, rendered with
`tokenizer.apply_chat_template(..., add_generation_prompt=True, tokenize=False)`.
A model without a chat template is refused.

## Decoding

`temperature=0.0, top_p=1.0, seed=0, n=1`, dtype bfloat16 for the whole study.
"""
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(md, encoding="utf-8")
    return p


def _stress_summary(results_dir: Path) -> dict | None:
    """Counts from the human-verified stress-set worksheet (None until it is verified)."""
    import csv

    p = Path(results_dir) / "stress_set" / "worksheet.csv"
    if not p.exists():
        return None
    with p.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or "verify(y/n)" not in rows[0]:
        return None
    verified = [r for r in rows if (r.get("verify(y/n)") or "").strip() in ("y", "n")]
    if not verified:
        return None

    def kind(r: dict) -> str:
        c = (r.get("corrected_answer_string") or "").strip()
        if not c:
            return "blank"
        return "multi" if "," in c else "single"

    parsed = [r for r in verified if (r.get("proposed_answer_string") or "").strip()]
    unparsed = [r for r in verified if not (r.get("proposed_answer_string") or "").strip()]

    def block(rs: list[dict]) -> dict:
        no = [r for r in rs if r.get("verify(y/n)") == "n"]
        return {"n": len(rs),
                "y": sum(1 for r in rs if r.get("verify(y/n)") == "y"),
                "no": len(no),
                "single": sum(1 for r in no if kind(r) == "single"),
                "multi": sum(1 for r in no if kind(r) == "multi"),
                "blank": sum(1 for r in no if kind(r) == "blank")}

    return {"rows": len(rows), "verified": len(verified),
            "parsed": block(parsed), "unparsed": block(unparsed)}


def _verified_section(results_dir: Path) -> list[str] | None:
    """Lines for the v0.2 verified rescoring section (None if `rescore` has not run)."""
    import csv as _csv

    summary = Path(results_dir) / "summary"
    eff_p = summary / "verified_effect.csv"
    if not eff_p.exists():
        return None
    with eff_p.open(encoding="utf-8") as fh:
        eff = list(_csv.DictReader(fh))
    lines = ["## Verified rescoring (v0.2 — human-verified readings folded in)", ""]
    lines.append(
        "Human readings from the verified stress set replace the strict parser on unparsed "
        "rows (`verified_single`: a single-option reading equal to the gold index counts "
        "correct; multi and blank stay wrong). `verified_scores.csv` has the per-cell "
        "numbers; strict accuracy is regression-guarded against `scores.csv`."
    )
    lines.append("")
    lines.append(_table(
        ["label", "n", "unparsed", "single", "multi", "blank", "single correct",
         "strict acc", "verified-single acc", "multi-gold acc", "gain pts"],
        [[r["label"], r["n"], r["n_unparsed"], r["n_single"], r["n_multi"], r["n_blank"],
          r["n_single_correct"], r["accuracy_strict"], r["accuracy_verified_single"],
          r["accuracy_verified_multi_gold"], r["strict_parser_loss_points"]] for r in eff],
    ))
    lines.append("")

    def _load(name: str):
        p = summary / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    fl0, fl1 = _load("variance_floor.json"), _load("verified_variance_floor.json")
    if fl0 and fl1:
        lines.append("Variance floor, before → after (worst-model range across the primary "
                     "Thai-orthography configs, points):")
        lines.append("")
        lines.append(_table(
            ["benchmark", "strict range", "verified range", "smallest gap > range (verified)"],
            [[b, fl0[b]["range_points"], fl1.get(b, {}).get("range_points"),
              fl1.get(b, {}).get("smallest_surviving_gap_points")] for b in sorted(fl0)],
        ))
        lines.append("")
    r0, r1 = _load("ranking.json"), _load("verified_ranking.json")
    if r0 and r1:
        lines.append(f"* Ranking stability (Kendall tau across config pairs): mean "
                     f"{r0.get('kendall_tau_mean')} → {r1.get('kendall_tau_mean')}, "
                     f"min {r0.get('kendall_tau_min')} → {r1.get('kendall_tau_min')}.")
    v0, v1 = _load("variance.json"), _load("verified_variance.json")
    if v0 and v1 and "terms" in v0 and "terms" in v1:
        lines.append(
            "* Variance decomposition: config partial η² "
            f"{v0['terms']['config']['partial_eta2']} → {v1['terms']['config']['partial_eta2']}"
            f", model {v0['terms']['model']['partial_eta2']} → "
            f"{v1['terms']['model']['partial_eta2']}, R² {v0.get('r2_full')} → "
            f"{v1.get('r2_full')}."
        )
    lines.append("")
    return lines


def build_report(results_dir: str | Path = "results", out_path: str | Path = "docs/REPORT.md",
                 log=print, subsets_dir: str | Path = "data/subsets",
                 strict: bool = False) -> Path:
    """Regenerate results/summary then write REPORT.md."""
    results_dir = Path(results_dir)
    summary_dir = results_dir / "summary"
    out = analyze(results_dir, summary_dir, subsets_dir=subsets_dir, strict=strict, log=log)
    manifest = load_manifest(results_dir)
    records = scan_results(results_dir)

    lines: list[str] = ["# ThaiEvalKit report", ""]
    lines.append(f"* git sha: `{manifest.get('git_sha', 'unknown')}`")
    lines.append(f"* dtype: `{manifest.get('dtype')}` · engine: `{manifest.get('engine')}` · "
                 f"gpu: `{manifest.get('gpu_name')}`")
    lines.append(f"* prompt_version: `{manifest.get('prompt_version', PROMPT_VERSION)}`")
    lines.append(f"* pilot run: `{manifest.get('pilot', False)}` · "
                 f"subsets seed: `{manifest.get('subsets_seed')}`")
    lines.append(f"* result rows: {len(records)}")
    models = manifest.get("models") or {}
    if models:
        lines.append("* models:")
        for mid, info in models.items():
            rev = (info.get("revision") or "")[:12]
            skip = info.get("skipped")
            lines.append(f"  * `{mid}` rev `{rev}`"
                         + (f" — **{skip}**" if skip else ""))
            multi = (info.get("tokenization") or {}).get("multi_token_symbols") or {}
            if multi:
                lines.append(f"    * multi-token symbols (finding): `{multi}`")
    lines.append("")

    # scores
    lines += ["## Scores", ""]
    scores = out["scores"]
    lines.append(_table(
        ["model", "config", "benchmark", "n", "accuracy", "parse_ok_rate", "n_unparsed",
         "accuracy_parseable"],
        [[s["model"], s["config"], s["benchmark"], s["n"], s["accuracy"], s["parse_ok_rate"],
          s["n_unparsed"], s["accuracy_parseable"]] for s in scores],
    ))
    lines.append("")

    lines += ["## Thai-orthography deltas (primary configs C01–C08, C12–C15)", ""]
    lines.append(_table(
        ["model", "benchmark", "n_configs", "acc_min", "acc_max", "delta_range",
         "argmin", "argmax"],
        [[d["model"], d["benchmark"], d["n_configs"], d["acc_min"], d["acc_max"],
          d["delta_range"], d["argmin_config"], d["argmax_config"]] for d in out["deltas"]],
    ))
    lines.append("")

    lines += ["## Reference-config effects (vs C00)", ""]
    ref_rows = []
    for r in out.get("reference", []) if isinstance(out.get("reference"), list) else []:
        ref_rows.append([r["model"], r["benchmark"], r["config"], r["accuracy"],
                         r["delta_vs_C00"]])
    if not ref_rows:
        # analyze() returns the summary dict; reference_effects.csv is on disk
        import csv

        p = summary_dir / "reference_effects.csv"
        if p.exists():
            with p.open(encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    ref_rows.append([r["model"], r["benchmark"], r["config"], r["accuracy"],
                                     r["delta_vs_C00"]])
    lines.append(_table(["model", "benchmark", "config", "accuracy", "delta_vs_C00"], ref_rows))
    lines.append("")

    lines += ["## Extraction effect (how much is lost to the parser)", ""]
    lines.append(_table(
        ["model", "benchmark", "strict C00", "thai_aware C06", "lenient C07",
         "thai_aware_gain", "extraction_gain"],
        [[e["model"], e["benchmark"], e["accuracy_strict_C00"], e["accuracy_thai_aware_C06"],
          e["accuracy_lenient_C07"], e["thai_aware_gain"], e["extraction_gain"]]
         for e in out["extraction"]],
    ))
    lines.append("")

    ranking = out["ranking"]
    lines += ["## Ranking stability", ""]
    lines.append(f"* Kendall tau (mean ordering) mean across config pairs: "
                 f"**{ranking.get('kendall_tau_mean')}**, min: **{ranking.get('kendall_tau_min')}**")
    lines.append("")
    lines.append(_table(
        ["model", "best rank", "worst rank", "range", "n rankings"],
        [[m, v["best"], v["worst"], v["range"], v["n_rankings"]]
         for m, v in sorted(ranking["rank_range"].items())],
    ))
    lines.append("")

    var = out["variance"]
    lines += ["## Variance decomposition", ""]
    if "terms" in var:
        lines.append(f"Design: `{var['design']}` · n_cells={var['n_cells']} · "
                     f"R²={var['r2_full']}")
        lines.append("")
        lines.append(_table(
            ["term", "df", "SS", "partial η²", "share of total SS"],
            [[k, v["df"], v["ss"], v["partial_eta2"], v["share_of_total_ss"]]
             for k, v in var["terms"].items()]
            + [["residual", var["residual"]["df"], var["residual"]["ss"], None,
                var["residual"]["share_of_total_ss"]]],
        ))
    else:
        lines.append(f"_Variance decomposition unavailable: {var.get('error')}_")
    lines.append("")

    floor = out["floor"]
    lines += ["## Variance floor", ""]
    lines.append(render_variance_floor_md(floor))

    lines += [
        "## ThaiEval reporting checklist",
        "",
        "1. **Prompt language** — instruction/answer-format language (th/en).",
        "2. **Shots** — 0-shot or k-shot, and which split the shots came from.",
        "3. **Option-symbol set** — `A/B/C/D`, `ก/ข/ค/ง`, `๑/๒/๓/๔`, `1/2/3/4`.",
        "4. **Extraction rule** — strict / Thai-aware / lenient, and the parse rate.",
        "5. **Decoding** — temperature, top_p, seed, dtype, max_new_tokens.",
        "6. **Max tokens** — the output token cap (32 generate vs 768 thinking).",
        "",
    ]

    # determinism, if measured
    det = manifest.get("determinism")
    if det:
        lines += ["## Determinism check", "",
                  f"`{det['model_id']}` · {det['config_id']} · {det['benchmark']} · "
                  f"n={det['n']} · cached={det['accuracy_cached']} · rerun="
                  f"{det['accuracy_rerun']} · **determinism_delta={det['determinism_delta']}**",
                  ""]

    stress = _stress_summary(results_dir)
    if stress:
        up, pa = stress["unparsed"], stress["parsed"]
        lines += [
            "## Extraction stress set (human verification)", "",
            f"* worksheet rows: {stress['rows']} · human-verified: {stress['verified']} "
            f"({100 * stress['verified'] / max(stress['rows'], 1):.1f} %) · "
            "`verified_by: human:native-speaker`", "",
        ]
        lines.append(_table(
            ["block", "rows", "verify y", "verify n", "single", "multi", "blank"],
            [["parsed anchors", pa["n"], pa["y"], pa["no"], pa["single"], pa["multi"], pa["blank"]],
             ["unparsed census", up["n"], up["y"], up["no"], up["single"], up["multi"],
              up["blank"]]],
        ))
        lines.append("")
        if up["n"]:
            lines.append(
                f"* strict-parser misses among the unparsed rows: "
                f"{up['single'] + up['multi']} / {up['n']} "
                f"({100 * (up['single'] + up['multi']) / up['n']:.1f} %) name a valid option "
                f"(single {up['single']} · multi {up['multi']}); {up['blank']} name no valid "
                f"option.")
            lines.append("")
        if pa["n"]:
            lines.append(f"* extractor reading right on the parsed anchors: {pa['y']} / {pa['n']}.")
            lines.append("")

    verified = _verified_section(results_dir)
    if verified:
        lines += verified

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_protocol(out_path.parent / "PROTOCOL.md")
    log(f"[report] wrote {out_path}")
    return out_path
