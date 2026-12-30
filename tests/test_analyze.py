"""Analysis outputs and runner cache behavior (§9, §10) on synthetic rows."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from thaievalkit.analyze import (
    analyze,
    compute_deltas,
    compute_extraction_effect,
    compute_ranking,
    compute_scores,
    compute_variance,
    compute_variance_floor,
    kendall_tau,
    render_variance_floor_md,
)
from thaievalkit.runner import (
    assert_unique_keys,
    cache_key,
    existing_keys,
    model_slug,
    raw_path,
    scan_results,
    load_subset,
    filter_to_subset,
    write_subset,
)
from thaievalkit.schema import CellResult, Item


def _row(model: str, config: str, bench: str, item: str, gold: int, parsed: int | None,
         correct: bool | None = None, method: str | None = None) -> CellResult:
    parse_ok = parsed is not None
    if correct is None:
        correct = parse_ok and parsed == gold
    return CellResult(
        key=f"{model}|{config}|{bench}|{item}",
        model_id=model,
        config_id=config,
        benchmark=bench,
        item_id=item,
        prompt_hash="p" * 64,
        raw_output=f"raw-{item}",
        parsed_index=parsed,
        parse_ok=parse_ok,
        method=method or ("symbol_exact" if parse_ok else "none"),
        gold_index=gold,
        correct=correct,
        n_prompt_tokens=100,
        n_output_tokens=5,
        shots_applied=0,
    )


def _tiny_records() -> list[CellResult]:
    """2 models × 2 benchmarks × configs {C00, C01, C06, C07} with 4 items each."""
    records = []
    # model accuracy profile: m1 strong, m2 weak
    acc = {
        ("m1", "thai_exam"): {"C00": 0.75, "C01": 0.50, "C06": 0.75, "C07": 1.00},
        ("m1", "belebele"): {"C00": 1.00, "C01": 1.00, "C06": 1.00, "C07": 1.00},
        ("m2", "thai_exam"): {"C00": 0.50, "C01": 0.25, "C06": 0.50, "C07": 0.75},
        ("m2", "belebele"): {"C00": 0.25, "C01": 0.50, "C06": 0.25, "C07": 0.25},
    }
    for (model, bench), by_cfg in acc.items():
        for cfg, r in by_cfg.items():
            n_correct = int(round(r * 4))
            for i in range(4):
                correct = i < n_correct
                records.append(_row(
                    model, cfg, bench, f"{bench}:test:{i}", gold=1,
                    parsed=1 if correct else (0 if cfg != "C07" else None),
                    correct=correct,
                ))
    return records


def _write_records(results_dir: Path, records: list[CellResult]) -> None:
    for r in records:
        p = raw_path(results_dir, r.model_id, r.config_id, r.benchmark)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(r.to_json() + "\n")


def test_scores_and_accuracy_math() -> None:
    records = _tiny_records()
    scores = compute_scores(records, subsets_dir="/nonexistent")
    assert len(scores) == 16
    row = next(s for s in scores if s["model"] == "m1" and s["config"] == "C01"
               and s["benchmark"] == "thai_exam")
    assert row["n"] == 4
    assert row["accuracy"] == pytest.approx(0.5)
    assert row["n_unparsed"] == 0
    assert row["parse_ok_rate"] == pytest.approx(1.0)
    assert row["accuracy_parseable"] == pytest.approx(0.5)
    # C07 wrong answers carry parsed_index None → unparsed (m2, 0.75 → 1 unparsed row)
    row7 = next(s for s in scores if s["model"] == "m2" and s["config"] == "C07"
                and s["benchmark"] == "thai_exam")
    assert row7["n_unparsed"] == 1
    assert row7["parse_ok_rate"] == pytest.approx(0.75)
    assert row7["accuracy_parseable"] == pytest.approx(1.0)


def test_unparsed_counts_as_wrong() -> None:
    records = [_row("m1", "C00", "thai_exam", "x:0", 0, None, correct=False,
                    method="none")]
    rows = compute_scores(records, subsets_dir="/nonexistent")
    assert rows[0]["accuracy"] == 0.0
    assert rows[0]["n_unparsed"] == 1
    assert rows[0]["accuracy_parseable"] is None


def test_deltas_use_primary_configs_only() -> None:
    records = _tiny_records()
    deltas = compute_deltas(records)
    # risk C00 is the reference config and must NOT enter the primary deltas
    for d in deltas:
        assert d["argmin_config"] != "C00" and d["argmax_config"] != "C00"
    d = next(x for x in deltas if x["model"] == "m1" and x["benchmark"] == "thai_exam")
    # primary configs present: C01 (0.50), C06 (0.75), C07 (1.00)
    assert d["n_configs"] == 3
    assert d["acc_min"] == pytest.approx(0.5)
    assert d["acc_max"] == pytest.approx(1.0)
    assert d["delta_range"] == pytest.approx(0.5)
    assert d["argmin_config"] == "C01" and d["argmax_config"] == "C07"

    # adding a corner config (C14, 1 wrong row → acc 0.0) widens the range
    records.append(_row("m1", "C14", "thai_exam", "thai_exam:test:0", 1, 0, correct=False))
    d = next(x for x in compute_deltas(records)
             if x["model"] == "m1" and x["benchmark"] == "thai_exam")
    assert d["n_configs"] == 4
    assert d["acc_min"] == pytest.approx(0.0)
    assert d["delta_range"] == pytest.approx(1.0)
    assert d["argmin_config"] == "C14"


def test_extraction_effect_gain() -> None:
    records = _tiny_records()
    rows = compute_extraction_effect(records)
    row = next(r for r in rows if r["model"] == "m1" and r["benchmark"] == "thai_exam")
    assert row["accuracy_strict_C00"] == pytest.approx(0.75)
    assert row["accuracy_thai_aware_C06"] == pytest.approx(0.75)
    assert row["accuracy_lenient_C07"] == pytest.approx(1.00)
    assert row["extraction_gain"] == pytest.approx(0.25)
    assert row["thai_aware_gain"] == pytest.approx(0.0)


def test_kendall_tau_basic() -> None:
    assert kendall_tau(["a", "b", "c"], ["a", "b", "c"]) == pytest.approx(1.0)
    assert kendall_tau(["a", "b", "c"], ["c", "b", "a"]) == pytest.approx(-1.0)
    assert kendall_tau(["a"], ["a"]) == 1.0


def test_ranking_and_variance_shapes() -> None:
    records = _tiny_records()
    ranking = compute_ranking(records)
    assert set(ranking["configs"]) == {"C00", "C01", "C06", "C07"}
    assert "C00|C01" in ranking["kendall_tau"]
    assert set(ranking["rank_range"]) == {"m1", "m2"}
    assert ranking["kendall_tau_min"] is not None

    var = compute_variance(records)
    assert var["n_cells"] == 16
    for term in ("model", "benchmark", "config", "model_x_benchmark"):
        assert term in var["terms"]
        assert 0.0 <= var["terms"][term]["partial_eta2"] <= 1.0
    assert var["r2_full"] is not None
    # balanced design -> exact ANOVA: main effects must be non-degenerate, shares sum to 1
    assert var.get("balanced") is True
    assert var["terms"]["model"]["partial_eta2"] > 0
    assert var["terms"]["config"]["partial_eta2"] > 0
    assert var["residual"]["df"] > 0
    shares = ([t["share_of_total_ss"] for t in var["terms"].values()]
              + [var["residual"]["share_of_total_ss"]])
    assert abs(sum(shares) - 1.0) < 1e-3


def test_variance_floor_sentence() -> None:
    records = _tiny_records()
    records.append(_row("m1", "C14", "thai_exam", "thai_exam:test:0", 1, 1))
    floor = compute_variance_floor(records)
    md = render_variance_floor_md(floor)
    assert "gaps under" in md and "inside harness noise on this benchmark" in md
    assert "thai_exam" in floor


def test_full_analyze_writes_artifacts(tmp_path: Path) -> None:
    records = _tiny_records()
    records.append(_row("m1", "C14", "thai_exam", "thai_exam:test:0", 1, 1))
    results = tmp_path / "results"
    _write_records(results, records)
    out = tmp_path / "summary"
    analyze(results, out, subsets_dir=tmp_path / "nosubsets", log=lambda *a: None)
    for f in ("scores.csv", "deltas.csv", "reference_effects.csv", "extraction_effect.csv",
              "ranking.json", "variance.json", "variance_floor.md"):
        assert (out / f).exists(), f
    ranking = json.loads((out / "ranking.json").read_text(encoding="utf-8"))
    assert ranking["configs"]["C00"]["ranking"]
    var = json.loads((out / "variance.json").read_text(encoding="utf-8"))
    assert var["terms"]["model"]["partial_eta2"] is not None


def test_duplicate_keys_are_caught(tmp_path: Path) -> None:
    r = _row("m1", "C00", "thai_exam", "x:0", 0, 0)
    p = raw_path(tmp_path, "m1", "C00", "thai_exam")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(r.to_json() + "\n" + r.to_json() + "\n", encoding="utf-8")
    with pytest.raises(AssertionError):
        assert_unique_keys(tmp_path)


def test_cache_key_changes_with_each_component() -> None:
    base = cache_key("m", "rev", "cfg", "prompt", 32)
    assert len(base) == 64
    assert base == cache_key("m", "rev", "cfg", "prompt", 32)
    assert cache_key("m2", "rev", "cfg", "prompt", 32) != base
    assert cache_key("m", "rev2", "cfg", "prompt", 32) != base
    assert cache_key("m", "rev", "cfg2", "prompt", 32) != base
    assert cache_key("m", "rev", "cfg", "prompt2", 32) != base
    assert cache_key("m", "rev", "cfg", "prompt", 768) != base


def test_raw_layout_and_roundtrip(tmp_path: Path) -> None:
    p = raw_path(tmp_path, "typhoon-ai/llama3.1-typhoon2-8b-instruct", "C00", "thai_exam")
    assert p == tmp_path / "raw" / "typhoon-ai__llama3.1-typhoon2-8b-instruct" / "C00" / "thai_exam.jsonl"
    assert model_slug("a/b") == "a__b"
    r = _row("m1", "C00", "thai_exam", "x:0", 0, 0)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(r.to_json() + "\n", encoding="utf-8")
    assert existing_keys(p) == {r.key}
    loaded = scan_results(tmp_path)
    assert len(loaded) == 1 and loaded[0].correct is True


def test_subset_roundtrip_and_filter(tmp_path: Path) -> None:
    items = [Item(id=f"belebele:tha_Thai:{i}", benchmark="belebele", context=None,
                  question="q", options=["a", "b"], answer_index=0) for i in range(5)]
    p = write_subset("belebele", [it.id for it in items[:3]], seed=0, out_dir=tmp_path)
    sub = load_subset("belebele", tmp_path.parent) if False else json.loads(
        p.read_text(encoding="utf-8"))
    assert sub["n"] == 3 and sub["seed"] == 0
    kept = filter_to_subset(items, sub)
    assert [it.id for it in kept] == [it.id for it in items[:3]]
    with pytest.raises(ValueError):
        filter_to_subset(items, {"ids": ["missing:id"], "n": 1, "seed": 0})
