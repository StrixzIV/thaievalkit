"""Analysis: metrics, ranking stability, variance decomposition, variance floor (§10).

Input: results/raw/**/*.jsonl. Output: results/summary/
  scores.csv
  deltas.csv
  reference_effects.csv
  extraction_effect.csv
  ranking.json
  variance.json
  variance_floor.md

Never edit numbers by hand — every table is regenerated here.
"""

from __future__ import annotations

import csv
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

from .config import PRIMARY_CONFIGS, REFERENCE_CONFIGS, load_configs_by_id
from .runner import load_subset_in, scan_results
from .schema import CellResult

SUMMARY_FILES = (
    "scores.csv", "deltas.csv", "reference_effects.csv", "extraction_effect.csv",
    "ranking.json", "variance.json", "variance_floor.md",
)


# --- helpers ------------------------------------------------------------------------------


def _write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in fieldnames})


def kendall_tau(a: list[str], b: list[str]) -> float:
    """Kendall tau-b between two orderings of the same model list."""
    if len(a) != len(b) or len(a) < 2:
        return 1.0
    pos_b = {m: i for i, m in enumerate(b)}
    concordant = discordant = ties_a = ties_b = 0
    for x, y in itertools.combinations(a, 2):
        da = a.index(x) - a.index(y)
        db = pos_b[x] - pos_b[y]
        if da == 0 and db == 0:
            continue
        if da == 0:
            ties_a += 1
        elif db == 0:
            ties_b += 1
        elif (da > 0) == (db > 0):
            concordant += 1
        else:
            discordant += 1
    n = len(a)
    total = n * (n - 1) / 2
    denom = math.sqrt((total - ties_a) * (total - ties_b))
    if denom == 0:
        return 1.0
    return (concordant - discordant) / denom


def _group_cells(records: list[CellResult]) -> dict[tuple[str, str, str], list[CellResult]]:
    """Group rows by (model_id, config_id, benchmark)."""
    groups: dict[tuple[str, str, str], list[CellResult]] = defaultdict(list)
    for r in records:
        groups[(r.model_id, r.config_id, r.benchmark)].append(r)
    return groups


# --- 1. scores.csv ------------------------------------------------------------------------


def compute_scores(records: list[CellResult], subsets_dir: str | Path = "data/subsets",
                   strict: bool = True, check_subset_size: bool = True) -> list[dict]:
    groups = _group_cells(records)
    rows: list[dict] = []
    for (model, config, benchmark), rows_ in sorted(groups.items()):
        n = len(rows_)
        n_correct = sum(1 for r in rows_ if r.correct)
        n_parse_ok = sum(1 for r in rows_ if r.parse_ok)
        accuracy = n_correct / n
        if strict:
            assert abs(sum(int(r.correct) for r in rows_) / n - accuracy) < 1e-12
            subset = load_subset_in(benchmark, subsets_dir)
            if check_subset_size and subset is not None:
                assert n == subset["n"], (
                    f"{model}/{config}/{benchmark}: n={n} != subset n={subset['n']}"
                )
                assert {r.item_id for r in rows_} == set(subset["ids"]), (
                    f"{model}/{config}/{benchmark}: item ids differ from the subset file"
                )
        rows.append({
            "model": model,
            "config": config,
            "benchmark": benchmark,
            "n": n,
            "accuracy": round(accuracy, 6),
            "parse_ok_rate": round(n_parse_ok / n, 6),
            "n_unparsed": n - n_parse_ok,
            "accuracy_parseable": round(n_correct / n_parse_ok, 6) if n_parse_ok else None,
            "n_prompt_tokens": sum(r.n_prompt_tokens for r in rows_),
            "n_output_tokens": sum(r.n_output_tokens for r in rows_),
        })
    return rows


# --- 2. deltas.csv / reference_effects.csv ------------------------------------------------


def _acc(records: list[CellResult]) -> float:
    return sum(1 for r in records if r.correct) / len(records) if records else None


def compute_deltas(records: list[CellResult]) -> list[dict]:
    """Per (model, benchmark): accuracy range across the PRIMARY Thai-orthography configs."""
    groups = _group_cells(records)
    by_mb: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for (model, config, benchmark), rows_ in groups.items():
        if config in PRIMARY_CONFIGS:
            by_mb[(model, benchmark)][config] = _acc(rows_)
    out = []
    for (model, benchmark), accs in sorted(by_mb.items()):
        if len(accs) < 2:
            continue
        lo_cfg = min(accs, key=lambda c: accs[c])
        hi_cfg = max(accs, key=lambda c: accs[c])
        out.append({
            "model": model,
            "benchmark": benchmark,
            "n_configs": len(accs),
            "acc_min": round(accs[lo_cfg], 6),
            "acc_max": round(accs[hi_cfg], 6),
            "delta_range": round(accs[hi_cfg] - accs[lo_cfg], 6),
            "argmin_config": lo_cfg,
            "argmax_config": hi_cfg,
        })
    return out


def compute_reference_effects(records: list[CellResult]) -> list[dict]:
    """Reference configs (C00, C09–C11) vs the C00 reference, per (model, benchmark)."""
    groups = _group_cells(records)
    by_mbc: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for (model, config, benchmark), rows_ in groups.items():
        if config in REFERENCE_CONFIGS:
            by_mbc[(model, benchmark)][config] = _acc(rows_)
    out = []
    for (model, benchmark), accs in sorted(by_mbc.items()):
        ref = accs.get("C00")
        for cfg_id in REFERENCE_CONFIGS:
            if cfg_id not in accs:
                continue
            out.append({
                "model": model,
                "benchmark": benchmark,
                "config": cfg_id,
                "accuracy": round(accs[cfg_id], 6),
                "delta_vs_C00": None if ref is None else round(accs[cfg_id] - ref, 6),
            })
    return out


# --- 3. extraction_effect.csv -------------------------------------------------------------


def compute_extraction_effect(records: list[CellResult]) -> list[dict]:
    """accuracy(C00 strict) vs accuracy(C06 thai_aware) vs accuracy(C07 lenient)."""
    groups = _group_cells(records)
    by_mbc: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for (model, config, benchmark), rows_ in groups.items():
        if config in ("C00", "C06", "C07"):
            by_mbc[(model, benchmark)][config] = _acc(rows_)
    out = []
    for (model, benchmark), accs in sorted(by_mbc.items()):
        if "C00" not in accs:
            continue
        row = {
            "model": model,
            "benchmark": benchmark,
            "accuracy_strict_C00": round(accs["C00"], 6),
            "accuracy_thai_aware_C06": round(accs["C06"], 6) if "C06" in accs else None,
            "accuracy_lenient_C07": round(accs["C07"], 6) if "C07" in accs else None,
        }
        row["thai_aware_gain"] = (
            None if row["accuracy_thai_aware_C06"] is None
            else round(row["accuracy_thai_aware_C06"] - accs["C00"], 6)
        )
        row["extraction_gain"] = (
            None if row["accuracy_lenient_C07"] is None
            else round(row["accuracy_lenient_C07"] - accs["C00"], 6)
        )
        out.append(row)
    return out


# --- 4. ranking.json ----------------------------------------------------------------------


def compute_ranking(records: list[CellResult]) -> dict:
    groups = _group_cells(records)
    configs = sorted({c for _, c, _ in groups})
    benchmarks = sorted({b for _, _, b in groups})
    models = sorted({m for m, _, _ in groups})

    by_config: dict[str, dict] = {}
    for cfg in configs:
        per_bench: dict[str, list[str]] = {}
        acc_grid: dict[str, dict[str, float]] = defaultdict(dict)
        for b in benchmarks:
            scores = {m: _acc(groups.get((m, cfg, b), [])) for m in models}
            scores = {m: s for m, s in scores.items() if s is not None}
            acc_grid[b] = scores
            per_bench[b] = sorted(scores, key=lambda m: (-scores[m], m))
        mean_acc = {}
        for m in models:
            vals = [acc_grid[b][m] for b in benchmarks if m in acc_grid[b]]
            if vals:
                mean_acc[m] = sum(vals) / len(vals)
        by_config[cfg] = {
            "by_benchmark": per_bench,
            "mean_accuracy": {m: round(v, 6) for m, v in mean_acc.items()},
            "ranking": sorted(mean_acc, key=lambda m: (-mean_acc[m], m)),
        }

    # kendall tau between every config pair: per benchmark + pooled mean ordering
    tau_pairs: dict[str, dict] = {}
    for c1, c2 in itertools.combinations(configs, 2):
        per_bench_tau = {}
        for b in benchmarks:
            a, bb = by_config[c1]["by_benchmark"].get(b, []), by_config[c2]["by_benchmark"].get(b, [])
            shared = [m for m in a if m in bb]
            if len(shared) >= 2:
                per_bench_tau[b] = round(
                    kendall_tau([m for m in a if m in shared], [m for m in bb if m in shared]), 6
                )
        a, bb = by_config[c1]["ranking"], by_config[c2]["ranking"]
        shared = [m for m in a if m in bb]
        mean_tau = round(
            kendall_tau([m for m in a if m in shared], [m for m in bb if m in shared]), 6
        ) if len(shared) >= 2 else None
        tau_pairs[f"{c1}|{c2}"] = {"by_benchmark": per_bench_tau, "mean": mean_tau}

    # per-model rank range (best/worst rank across all configs × benchmarks)
    rank_range: dict[str, dict] = {}
    for m in models:
        ranks: dict[str, int] = {}
        for cfg in configs:
            for b in benchmarks:
                order = by_config[cfg]["by_benchmark"].get(b, [])
                if m in order:
                    ranks[f"{cfg}:{b}"] = order.index(m) + 1
        if ranks:
            best = min(ranks.values())
            worst = max(ranks.values())
            rank_range[m] = {
                "best": best,
                "worst": worst,
                "range": worst - best,
                "n_rankings": len(ranks),
                "at_best": sorted(k for k, v in ranks.items() if v == best),
                "at_worst": sorted(k for k, v in ranks.items() if v == worst),
            }

    tau_values = [v["mean"] for v in tau_pairs.values() if v["mean"] is not None]
    return {
        "configs": by_config,
        "kendall_tau": tau_pairs,
        "kendall_tau_mean": round(sum(tau_values) / len(tau_values), 6) if tau_values else None,
        "kendall_tau_min": min(tau_values) if tau_values else None,
        "rank_range": rank_range,
    }


# --- 5. variance.json ---------------------------------------------------------------------


def _dummy_cols(keys: list[tuple], levels: list[tuple]) -> list[list[float]]:
    cols = []
    for lv in levels[1:]:  # drop first level (reference)
        cols.append([1.0 if k == lv else 0.0 for k in keys])
    return cols


def _ols_ss(X: list[list[float]], y: list[float]) -> tuple[float, int]:
    """Return (SS_resid, rank) for least squares of y on X."""
    import numpy as np

    Xa = np.asarray(X, dtype=float)
    ya = np.asarray(y, dtype=float)
    beta, *_ = np.linalg.lstsq(Xa, ya, rcond=None)
    resid = ya - Xa @ beta
    ss = float(resid @ resid)
    rank = int(np.linalg.matrix_rank(Xa))
    return ss, rank


def _sum_to_zero_codes(keys, levels):
    """Effect coding: one column per level except the last (+1 on own level, -1 on last)."""
    cols = []
    for lv in levels[:-1]:
        cols.append([1.0 if k == lv else (-1.0 if k == levels[-1] else 0.0) for k in keys])
    return cols


def _balanced_anova(cells: list[tuple[str, str, str, float]]) -> dict:
    """Classic balanced three-way ANOVA with a model:benchmark interaction.

    cells are (model, benchmark, config, accuracy) with every combination present.
    Balanced design -> exact sums of squares, no regression needed.
    """
    from collections import defaultdict

    y = [c[3] for c in cells]
    n = len(y)
    grand = sum(y) / n
    models = sorted({c[0] for c in cells})
    benches = sorted({c[1] for c in cells})
    configs = sorted({c[2] for c in cells})

    def mean_of(pred):
        vals = [v for v, c in zip(y, cells) if pred(c)]
        return sum(vals) / len(vals) if vals else 0.0

    ss_total = sum((v - grand) ** 2 for v in y)
    m_mean = {m: mean_of(lambda c, m=m: c[0] == m) for m in models}
    b_mean = {b: mean_of(lambda c, b=b: c[1] == b) for b in benches}
    c_mean = {k: mean_of(lambda c, k=k: c[2] == k) for k in configs}
    mb_mean = {(m, b): mean_of(lambda c, m=m, b=b: c[0] == m and c[1] == b)
               for m in models for b in benches}

    ss_model = len(benches) * len(configs) * sum((m_mean[m] - grand) ** 2 for m in models)
    ss_bench = len(models) * len(configs) * sum((b_mean[b] - grand) ** 2 for b in benches)
    ss_config = len(models) * len(benches) * sum((c_mean[k] - grand) ** 2 for k in configs)
    ss_mb = len(configs) * sum(
        (mb_mean[(m, b)] - m_mean[m] - b_mean[b] + grand) ** 2
        for m in models for b in benches
    )
    ss_resid = ss_total - ss_model - ss_bench - ss_config - ss_mb

    def term(ss, df):
        return {
            "df": df,
            "ss": round(ss, 8),
            "partial_eta2": round(ss / (ss + ss_resid), 6) if (ss + ss_resid) > 0 else None,
            "share_of_total_ss": round(ss / ss_total, 6) if ss_total > 0 else None,
        }

    return {
        "design": "accuracy ~ model + benchmark + config + model:benchmark (balanced ANOVA)",
        "n_cells": n,
        "n_models": len(models),
        "n_benchmarks": len(benches),
        "n_configs": len(configs),
        "balanced": True,
        "ss_total": round(ss_total, 8),
        "ss_residual": round(ss_resid, 8),
        "r2_full": round((ss_total - ss_resid) / ss_total, 6) if ss_total > 0 else None,
        "terms": {
            "model": term(ss_model, len(models) - 1),
            "benchmark": term(ss_bench, len(benches) - 1),
            "config": term(ss_config, len(configs) - 1),
            "model_x_benchmark": term(ss_mb, (len(models) - 1) * (len(benches) - 1)),
        },
        "residual": {
            "df": n - (1 + (len(models) - 1) + (len(benches) - 1) + (len(configs) - 1)
                       + (len(models) - 1) * (len(benches) - 1)),
            "ss": round(ss_resid, 8),
            "share_of_total_ss": round(ss_resid / ss_total, 6) if ss_total > 0 else None,
        },
    }


def compute_variance(records: list[CellResult]) -> dict:
    """Variance decomposition on cell accuracy (partial eta^2 per factor).

    Design: accuracy ~ model + benchmark + config + model:benchmark.
    Balanced cells (all combinations present) use exact balanced ANOVA; otherwise a
    type-III drop-one SS via sum-to-zero (effect) coding, so the interaction does not
    alias the main effects. partial_eta2 = SS_term / (SS_term + SS_residual_full).
    """
    groups = _group_cells(records)
    keys, y = [], []
    for (model, config, benchmark), rows_ in sorted(groups.items()):
        keys.append((model, benchmark, config))
        y.append(_acc(rows_))
    n = len(y)
    if n < 4:
        return {"n_cells": n, "error": "not enough cells for variance decomposition"}

    models = sorted({k[0] for k in keys})
    benchmarks = sorted({k[1] for k in keys})
    configs = sorted({k[2] for k in keys})
    cells = [(k[0], k[1], k[2], v) for k, v in zip(keys, y)]
    balanced = n == len(models) * len(benchmarks) * len(configs)
    if balanced:
        return _balanced_anova(cells)

    # unbalanced fallback: type-III SS via sum-to-zero (effect) coding
    mb_pairs = sorted({(k[0], k[1]) for k in keys})
    one = [1.0] * n
    m_codes = _sum_to_zero_codes([k[0] for k in keys], models)
    b_codes = _sum_to_zero_codes([k[1] for k in keys], benchmarks)
    c_codes = _sum_to_zero_codes([k[2] for k in keys], configs)
    mb_codes = [[a * b for a, b in zip(mc, bc)] for mc in m_codes for bc in b_codes]
    terms = {"model": m_codes, "benchmark": b_codes, "config": c_codes,
             "model_x_benchmark": mb_codes}

    full_cols = [one]
    for cols in terms.values():
        full_cols.extend(cols)
    X_full = [[full_cols[j][i] for j in range(len(full_cols))] for i in range(n)]
    ss_resid_full, rank_full = _ols_ss(X_full, y)
    y_mean = sum(y) / n
    ss_total = sum((v - y_mean) ** 2 for v in y)

    out_terms: dict[str, dict] = {}
    for name, cols in terms.items():
        reduced_cols = [one]
        for other, ocols in terms.items():
            if other != name:
                reduced_cols.extend(ocols)
        X_red = [[reduced_cols[j][i] for j in range(len(reduced_cols))] for i in range(n)]
        ss_red, rank_red = _ols_ss(X_red, y)
        ss_term = max(ss_red - ss_resid_full, 0.0)
        out_terms[name] = {
            "df": max(rank_full - rank_red, 0),
            "ss": round(ss_term, 8),
            "partial_eta2": round(ss_term / (ss_term + ss_resid_full), 6)
            if (ss_term + ss_resid_full) > 0 else None,
            "share_of_total_ss": round(ss_term / ss_total, 6) if ss_total > 0 else None,
        }

    return {
        "design": "accuracy ~ model + benchmark + config + model:benchmark (type-III, effect coding)",
        "n_cells": n,
        "n_models": len(models),
        "n_benchmarks": len(benchmarks),
        "n_configs": len(configs),
        "balanced": False,
        "ss_total": round(ss_total, 8),
        "ss_residual": round(ss_resid_full, 8),
        "r2_full": round((ss_total - ss_resid_full) / ss_total, 6) if ss_total > 0 else None,
        "terms": out_terms,
        "residual": {
            "df": n - rank_full,
            "ss": round(ss_resid_full, 8),
            "share_of_total_ss": round(ss_resid_full / ss_total, 6) if ss_total > 0 else None,
        },
    }


# --- 6. variance_floor.md -----------------------------------------------------------------


def compute_variance_floor(records: list[CellResult]) -> dict:
    """Headline number: Thai-orthography-induced accuracy range per benchmark.

    For each benchmark:
      range_points  = max over models of (max − min accuracy across PRIMARY configs) × 100
      per_model     = {model: {delta_range, acc_min, acc_max, argmin, argmax}}
      smallest_surviving_gap = smallest gap between two models' mean accuracy (over the
        primary configs) that is LARGER than that range (None if no pair clears it)
    """
    groups = _group_cells(records)
    primary_accs: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for (model, config, benchmark), rows_ in groups.items():
        if config in PRIMARY_CONFIGS:
            primary_accs[(model, benchmark)][config] = _acc(rows_)

    benchmarks = sorted({b for _, b in primary_accs})
    result: dict[str, dict] = {}
    for b in benchmarks:
        per_model: dict[str, dict] = {}
        for (m, bb), accs in primary_accs.items():
            if bb != b or len(accs) < 2:
                continue
            lo = min(accs, key=lambda c: accs[c])
            hi = max(accs, key=lambda c: accs[c])
            per_model[m] = {
                "delta_range": round(accs[hi] - accs[lo], 6),
                "acc_min": round(accs[lo], 6),
                "acc_max": round(accs[hi], 6),
                "argmin_config": lo,
                "argmax_config": hi,
                "mean_accuracy": round(sum(accs.values()) / len(accs), 6),
            }
        if not per_model:
            continue
        worst = max(per_model, key=lambda m: per_model[m]["delta_range"])
        range_acc = per_model[worst]["delta_range"]
        mean_scores = sorted(per_model[m]["mean_accuracy"] for m in per_model)
        gaps = [b_ - a for a, b_ in zip(mean_scores, mean_scores[1:])]
        surviving = [g for g in gaps if g > range_acc]
        result[b] = {
            "range_points": round(range_acc * 100, 2),
            "worst_model": worst,
            "mean_range_points": round(
                100 * sum(v["delta_range"] for v in per_model.values()) / len(per_model), 2
            ),
            "per_model": per_model,
            "smallest_surviving_gap_points": round(min(surviving) * 100, 2) if surviving else None,
        }
    return result


def render_variance_floor_md(floor: dict) -> str:
    lines = [
        "# Variance floor — Thai-orthography configs",
        "",
        "Range of accuracy movement induced by the primary Thai-orthography configs",
        "(C01–C08, C12–C15) on each benchmark, in points of accuracy.",
        "",
    ]
    if not floor:
        lines += ["_No primary-config cells available yet._", ""]
        return "\n".join(lines)
    for b in sorted(floor):
        f = floor[b]
        lines.append(f"## {b}")
        lines.append("")
        lines.append(
            f"* worst-case range across models (delta_range × 100): **{f['range_points']} points**"
            f" (model `{f['worst_model']}`)"
        )
        lines.append(f"* mean range across models: {f['mean_range_points']} points")
        if f["smallest_surviving_gap_points"] is None:
            lines.append("* smallest gap between two models larger than that range: **none**")
        else:
            lines.append(
                f"* smallest gap between two models larger than that range: "
                f"**{f['smallest_surviving_gap_points']} points**"
            )
        lines.append(
            f"* gaps under {f['range_points']} points are inside harness noise on this benchmark."
        )
        lines.append("")
        lines.append("| model | delta_range (pts) | argmin | argmax | acc_min | acc_max |")
        lines.append("|---|---|---|---|---|---|")
        for m in sorted(f["per_model"]):
            p = f["per_model"][m]
            lines.append(
                f"| {m} | {round(p['delta_range'] * 100, 2)} | {p['argmin_config']} | "
                f"{p['argmax_config']} | {p['acc_min']} | {p['acc_max']} |"
            )
        lines.append("")
    return "\n".join(lines) + "\n"


# --- orchestration ------------------------------------------------------------------------


def compute_parseability_effect(records: list[CellResult]) -> list[dict]:
    """Per (model, config, benchmark) parse_ok rate — saved into scores.csv already."""
    return compute_scores(records, strict=False)


def analyze(results_dir: str | Path = "results", out_dir: str | Path | None = None,
            subsets_dir: str | Path = "data/subsets", strict: bool = False,
            log=print) -> dict:
    """Read results/raw and write every summary artifact to results/summary/."""
    results_dir = Path(results_dir)
    out_dir = Path(out_dir) if out_dir else results_dir / "summary"
    out_dir.mkdir(parents=True, exist_ok=True)

    records = scan_results(results_dir)
    if not records:
        raise ValueError(f"no results found under {results_dir / 'raw'}")

    # The full-sweep sanity check (n per cell == subset size) is relaxed for pilot runs,
    # which are recorded with `pilot: true` in the manifest.
    from .runner import load_manifest

    is_pilot = bool(load_manifest(results_dir).get("pilot", False))
    # `strict=True` forces the full-sweep n == subset-size assertion even when the
    # manifest carries `pilot: true` (a full sweep reuses pilot rows via the cache).
    scores = compute_scores(records, subsets_dir=subsets_dir,
                            check_subset_size=strict or not is_pilot)
    deltas = compute_deltas(records)
    reference = compute_reference_effects(records)
    extraction = compute_extraction_effect(records)
    ranking = compute_ranking(records)
    variance = compute_variance(records)
    floor = compute_variance_floor(records)

    _write_csv(out_dir / "scores.csv", scores, [
        "model", "config", "benchmark", "n", "accuracy", "parse_ok_rate", "n_unparsed",
        "accuracy_parseable", "n_prompt_tokens", "n_output_tokens",
    ])
    _write_csv(out_dir / "deltas.csv", deltas, [
        "model", "benchmark", "n_configs", "acc_min", "acc_max", "delta_range",
        "argmin_config", "argmax_config",
    ])
    _write_csv(out_dir / "reference_effects.csv", reference, [
        "model", "benchmark", "config", "accuracy", "delta_vs_C00",
    ])
    _write_csv(out_dir / "extraction_effect.csv", extraction, [
        "model", "benchmark", "accuracy_strict_C00", "accuracy_thai_aware_C06",
        "accuracy_lenient_C07", "thai_aware_gain", "extraction_gain",
    ])
    (out_dir / "ranking.json").write_text(
        json.dumps(ranking, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "variance.json").write_text(
        json.dumps(variance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "variance_floor.md").write_text(
        render_variance_floor_md(floor), encoding="utf-8")

    # machine-readable copy of the floor for report/handoff
    (out_dir / "variance_floor.json").write_text(
        json.dumps(floor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    log(f"[analyze] {len(records)} rows -> {out_dir} ({len(scores)} cells, "
        f"{len(deltas)} delta rows, floor benchmarks={len(floor)})")
    return {"scores": scores, "deltas": deltas, "extraction": extraction,
            "ranking": ranking, "variance": variance, "floor": floor}
