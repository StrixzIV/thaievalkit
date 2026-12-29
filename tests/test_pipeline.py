"""End-to-end smoke over the report / stress writers on synthetic cached rows."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from thaievalkit.report import build_report
from thaievalkit.runner import raw_path
from thaievalkit.schema import CellResult
from thaievalkit.stress import WORKSHEET_COLUMNS, build_stress_set


def _row(model, config, bench, item, gold, parsed, correct=None):
    parse_ok = parsed is not None
    if correct is None:
        correct = parse_ok and parsed == gold
    return CellResult(
        key=f"{model}|{config}|{bench}|{item}",
        model_id=model, config_id=config, benchmark=bench, item_id=item,
        prompt_hash="p" * 64, raw_output="raw", parsed_index=parsed,
        parse_ok=parse_ok, method="symbol_exact" if parse_ok else "none",
        gold_index=gold, correct=correct, n_prompt_tokens=10, n_output_tokens=2,
    )


def _seed(tmp_path: Path):
    results = tmp_path / "results"
    data = tmp_path / "data"
    rows = []
    for model in ("m1", "m2"):
        for cfg in ("C00", "C01", "C06", "C07"):
            for i in range(2):
                rows.append(_row(model, cfg, "thai_exam", f"thai_exam:onet:{i}", 0, 0,
                                 correct=(i == 0)))
    # one unparsed row (must always land in the stress set)
    rows.append(_row("m1", "C00", "belebele", "belebele:tha_Thai:0", 1, None,
                     correct=False, ))
    for r in rows:
        p = raw_path(results, r.model_id, r.config_id, r.benchmark)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(r.to_json() + "\n")
    for bench in ("thai_exam", "belebele"):
        sdir = data / "subsets"
        sdir.mkdir(parents=True, exist_ok=True)
        n = 2 if bench == "thai_exam" else 1
        (sdir / f"{bench}.json").write_text(
            json.dumps({"benchmark": bench, "seed": 0, "n": n,
                        "ids": [f"{bench}:{'onet' if bench == 'thai_exam' else 'tha_Thai'}:{i}"
                                for i in range(n)]}), encoding="utf-8")
    raw = data / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    (raw / "thai_exam.jsonl").write_text(
        json.dumps({"id": "thai_exam:onet:0", "options": ["ตัวเลือกแรก", "ตัวเลือกที่สอง"],
                    "answer_index": 0}, ensure_ascii=False) + "\n", encoding="utf-8")
    return results, data


def test_report_builds(tmp_path: Path) -> None:
    results, data = _seed(tmp_path)
    out = tmp_path / "REPORT.md"
    build_report(results, out, subsets_dir=data / "subsets", log=lambda *a: None)
    text = out.read_text(encoding="utf-8")
    assert "# ThaiEvalKit report" in text
    assert "## Scores" in text and "## Extraction effect" in text
    assert (tmp_path / "PROTOCOL.md").exists()
    assert "PROMPT_VERSION" in (tmp_path / "PROTOCOL.md").read_text(encoding="utf-8")
    for f in ("scores.csv", "deltas.csv", "reference_effects.csv", "extraction_effect.csv",
              "ranking.json", "variance.json", "variance_floor.md"):
        assert (results / "summary" / f).exists()


def test_stress_set_includes_unparsed_and_columns(tmp_path: Path) -> None:
    results, data = _seed(tmp_path)
    path = build_stress_set(results, results / "stress_set", data_dir=data, n_target=10,
                            seed=0)
    with path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert list(rows[0].keys()) == WORKSHEET_COLUMNS
    assert any(r["item_id"] == "belebele:tha_Thai:0" for r in rows)
    assert all(r["verify(y/n)"] == "" for r in rows)
    meta = json.loads((path.parent / "worksheet_meta.json").read_text(encoding="utf-8"))
    assert meta["verification"]["verified_by"] is None  # never fabricated
    # human-review companion: same rows, with item text resolved
    review = path.parent / "worksheet_review.csv"
    assert review.exists()
    with review.open(encoding="utf-8") as fh:
        rrows = list(csv.DictReader(fh))
    assert len(rrows) == len(rows)
    assert {"question", "options", "proposed_option_text", "gold_option_text"} <= set(rrows[0])
    # gold option text is filled from the raw snapshot when available
    row = next(r for r in rows if r["item_id"] == "thai_exam:onet:0")
    assert row["gold_option_text"] == "ตัวเลือกแรก"


def test_pilot_results_skip_subset_size_assert(tmp_path: Path) -> None:
    """A `pilot: true` manifest relaxes the n == subset size check (G2 analysis)."""
    results, data = _seed(tmp_path)
    # subset claims n=50 but only 2 rows exist — must not assert when pilot=true
    (data / "subsets" / "thai_exam.json").write_text(
        json.dumps({"benchmark": "thai_exam", "seed": 0, "n": 50,
                    "ids": [f"thai_exam:onet:{i}" for i in range(2)]}), encoding="utf-8")
    (results / "manifest.json").write_text(json.dumps({"pilot": True}), encoding="utf-8")
    out = tmp_path / "REPORT.md"
    build_report(results, out, subsets_dir=data / "subsets", log=lambda *a: None)
    assert out.exists()

    # --strict forces the assertion back on (G4 verification path)
    import pytest

    with pytest.raises(AssertionError):
        build_report(results, tmp_path / "REPORT_strict.md", subsets_dir=data / "subsets",
                     strict=True, log=lambda *a: None)
