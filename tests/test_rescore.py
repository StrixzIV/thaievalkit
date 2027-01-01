"""Tests for the v0.2 human-verified rescoring (rescore.py)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from thaievalkit.rescore import (
    SYMBOL_ALPHABETS,
    SYMBOL_TO_INDEX,
    _score_rows,
    join_stats,
    parse_corrected,
    rescore,
    verified_map,
)
from thaievalkit.runner import scan_results
from thaievalkit.schema import CellResult


def _rec(key: str, item_id: str, raw_output: str, *, model="m1", config="C00",
         benchmark="thai_exam", gold_index=0, parse_ok=True, parsed_index=0,
         correct=True) -> CellResult:
    return CellResult(
        key=key, model_id=model, config_id=config, benchmark=benchmark, item_id=item_id,
        prompt_hash="p", raw_output=raw_output, parsed_index=parsed_index,
        parse_ok=parse_ok, method="symbol_exact" if parse_ok else "none",
        gold_index=gold_index, correct=correct, n_prompt_tokens=5, n_output_tokens=1,
    )


# --- the symbol map -----------------------------------------------------------------------


def test_symbol_map_covers_all_four_alphabets() -> None:
    assert set(SYMBOL_ALPHABETS) == {"latin_upper", "thai_letters", "thai_digits",
                                     "arabic_digits"}
    for name, alphabet in SYMBOL_ALPHABETS.items():
        assert len(alphabet) == 5, name
        for pos, sym in enumerate(alphabet):
            assert SYMBOL_TO_INDEX[sym] == pos
            assert parse_corrected(sym) == [pos]
    assert len(SYMBOL_TO_INDEX) == 20
    # the canonical Thai-letter reading of Latin C is ค (position 2)
    assert parse_corrected("A") == parse_corrected("ก") == parse_corrected("๑") == \
        parse_corrected("1") == [0]
    assert parse_corrected("C") == parse_corrected("ค") == [2]


def test_parse_corrected_multi_blank_and_invalid() -> None:
    assert parse_corrected("") == []
    assert parse_corrected("   ") == []
    assert parse_corrected("A,B,D") == [0, 1, 3]
    assert parse_corrected("ข,ค") == [1, 2]
    assert parse_corrected("D,A") == [0, 3]          # sorted, presented order
    assert parse_corrected("A,A") == [0]             # deduped
    assert parse_corrected("๑, ๓") == [0, 2]
    with pytest.raises(ValueError):
        parse_corrected("Z")


def test_verified_map_rejects_conflicting_verdicts_for_one_key() -> None:
    rows = [
        {"item_id": "i1", "raw_output": "ก", "verify(y/n)": "n", "corrected_answer_string": "ข"},
        {"item_id": "i1", "raw_output": "ก", "verify(y/n)": "n", "corrected_answer_string": "ค"},
    ]
    with pytest.raises(AssertionError):
        verified_map(rows)
    same = [
        {"item_id": "i1", "raw_output": "ก", "verify(y/n)": "n", "corrected_answer_string": "ข"},
        {"item_id": "i1", "raw_output": "ก", "verify(y/n)": "n", "corrected_answer_string": "ข"},
    ]
    vmap = verified_map(same)
    assert list(vmap) == [("i1", "ก")] and vmap[("i1", "ก")]["indices"] == [1]


# --- the join / expansion -----------------------------------------------------------------


def test_join_stats_counts_distinct_rows_not_multiset_expansion() -> None:
    # three unparsed sweep rows share one (item_id, raw_output) key, one parsed row too
    recs = [
        _rec("k1", "thai_exam:onet:0", "สอง", parse_ok=False, parsed_index=None,
             correct=False, gold_index=0),
        _rec("k2", "thai_exam:onet:0", "สอง", model="m2", parse_ok=False,
             parsed_index=None, correct=False, gold_index=0),
        _rec("k3", "thai_exam:onet:0", "สอง", model="m3", parse_ok=False,
             parsed_index=None, correct=False, gold_index=0),
        _rec("k4", "thai_exam:onet:0", "สอง", model="m4", parse_ok=True, correct=True),
        _rec("k5", "thai_exam:onet:1", "ก", parse_ok=True, correct=True),
    ]
    sheet = [{"item_id": "thai_exam:onet:0", "raw_output": "สอง", "verify(y/n)": "n",
              "corrected_answer_string": "ข"}] * 3
    vmap = verified_map(sheet)
    st = join_stats(recs, sheet, vmap)
    assert st["n_unparsed_sweep"] == 3 and st["n_unparsed_covered"] == 3
    assert st["n_unparsed_expanded_pairs"] == 9        # 3 worksheet rows x 3 sweep rows
    assert st["n_covered_all_rows"] == 4               # 3 unparsed + 1 parsed sharing the key
    assert st["worksheet_keys"] == 1 and st["worksheet_rows"] == 3


def test_join_stats_asserts_full_unparsed_coverage() -> None:
    recs = [
        _rec("k1", "item0", "สอง", parse_ok=False, parsed_index=None, correct=False),
        _rec("k2", "item0", "สาม", parse_ok=False, parsed_index=None, correct=False),
    ]
    sheet = [{"item_id": "item0", "raw_output": "สอง", "verify(y/n)": "n",
              "corrected_answer_string": "ข"}]
    with pytest.raises(AssertionError):
        join_stats(recs, sheet, verified_map(sheet))


# --- scoring semantics --------------------------------------------------------------------


def test_score_rows_single_multi_blank_semantics() -> None:
    recs = [
        _rec("a", "i1", "ข", gold_index=1, parse_ok=False, parsed_index=None, correct=False),
        _rec("b", "i1", "A,B", gold_index=1, parse_ok=False, parsed_index=None, correct=False),
        _rec("c", "i1", "A,C", gold_index=1, parse_ok=False, parsed_index=None, correct=False),
        _rec("d", "i1", "", gold_index=1, parse_ok=False, parsed_index=None, correct=False),
        _rec("e", "i1", "D", gold_index=3, parse_ok=True, correct=True),
    ]
    sheet = [
        {"item_id": "i1", "raw_output": "ข", "verify(y/n)": "n", "corrected_answer_string": "ข"},
        {"item_id": "i1", "raw_output": "A,B", "verify(y/n)": "n", "corrected_answer_string": "A,B"},
        {"item_id": "i1", "raw_output": "A,C", "verify(y/n)": "n", "corrected_answer_string": "A,C"},
        {"item_id": "i1", "raw_output": "", "verify(y/n)": "n", "corrected_answer_string": ""},
    ]
    scored = {s["row"].key: s for s in _score_rows(recs, verified_map(sheet))}
    # single reading == gold -> verified single correct, not multi
    assert scored["a"]["kind"] == "single" and scored["a"]["single_correct"]
    assert scored["a"]["verified_single_correct"] and scored["a"]["verified_multi_correct"]
    # multi list containing gold -> ONLY the multi sensitivity counts it
    assert scored["b"]["kind"] == "multi"
    assert not scored["b"]["verified_single_correct"]
    assert scored["b"]["verified_multi_correct"] and scored["b"]["multi_gold_correct"]
    # multi list not containing gold -> wrong everywhere
    assert scored["c"]["kind"] == "multi" and not scored["c"]["verified_multi_correct"]
    # blank -> wrong everywhere, kind blank
    assert scored["d"]["kind"] == "blank" and not scored["d"]["verified_single_correct"]
    # parsed rows keep their strict outcome (no reading applied)
    assert scored["e"]["kind"] is None and scored["e"]["verified_single_correct"]


# --- end to end ---------------------------------------------------------------------------


def _write_sweep(root: Path, records: list[CellResult]) -> None:
    for r in records:
        p = root / "raw" / r.model_id.replace("/", "__") / r.config_id / f"{r.benchmark}.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(r.to_json() + "\n")


def _write_worksheet(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["item_id", "benchmark", "raw_output", "gold_option_text",
              "proposed_answer_string", "corrected_answer_string", "verify(y/n)"]
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def _mini_case(tmp_path: Path):
    """2 models x 2 configs (C01, C02) x 1 benchmark x 2 items — 8 sweep rows."""
    rows = [
        # m1 C01: item0 parsed correct; item1 unparsed "สอง" -> reading ข (1) == gold 1
        _rec("k1", "thai_exam:onet:0", "ก", model="m1", config="C01", gold_index=0,
             parse_ok=True, correct=True),
        _rec("k2", "thai_exam:onet:1", "สอง", model="m1", config="C01", gold_index=1,
             parse_ok=False, parsed_index=None, correct=False),
        # m1 C02: item0 unparsed "ข" (1) != gold 0; item1 unparsed blank
        _rec("k3", "thai_exam:onet:0", "ข", model="m1", config="C02", gold_index=0,
             parse_ok=False, parsed_index=None, correct=False),
        _rec("k4", "thai_exam:onet:1", "", model="m1", config="C02", gold_index=1,
             parse_ok=False, parsed_index=None, correct=False),
        # m2 C01: item0 unparsed "สอง" -> reading ก (0) == gold 0; item1 parsed correct
        _rec("k5", "thai_exam:onet:0", "สอง", model="m2", config="C01", gold_index=0,
             parse_ok=False, parsed_index=None, correct=False),
        _rec("k6", "thai_exam:onet:1", "ข", model="m2", config="C01", gold_index=1,
             parse_ok=True, correct=True),
        # m2 C02: item0 unparsed "ข" (1) != gold 0; item1 unparsed multi "A,B" (gold 1 in)
        _rec("k7", "thai_exam:onet:0", "ข", model="m2", config="C02", gold_index=0,
             parse_ok=False, parsed_index=None, correct=False),
        _rec("k8", "thai_exam:onet:1", "A,B", model="m2", config="C02", gold_index=1,
             parse_ok=False, parsed_index=None, correct=False),
    ]
    sheet = [
        {"item_id": "thai_exam:onet:1", "raw_output": "สอง", "corrected_answer_string": "ข"},
        {"item_id": "thai_exam:onet:0", "raw_output": "ข", "corrected_answer_string": "ข"},
        {"item_id": "thai_exam:onet:1", "raw_output": "", "corrected_answer_string": ""},
        {"item_id": "thai_exam:onet:0", "raw_output": "สอง", "corrected_answer_string": "ก"},
        {"item_id": "thai_exam:onet:1", "raw_output": "A,B", "corrected_answer_string": "A,B"},
    ]
    for i, s in enumerate(sheet):
        s.update({"benchmark": "thai_exam", "gold_option_text": "", "proposed_answer_string": "",
                  "verify(y/n)": "n"})
    return rows, sheet


def test_rescore_end_to_end_and_strict_regression_guard(tmp_path: Path) -> None:
    rows, sheet = _mini_case(tmp_path)
    results = tmp_path / "results"
    _write_sweep(results, rows)
    ws = results / "stress_set" / "worksheet.csv"
    _write_worksheet(ws, sheet)

    out = rescore(results, worksheet=ws, out_dir=results / "summary", log=lambda *a: None)
    by = {(r["model"], r["config"], r["benchmark"]): r for r in out["scores"]}
    # (1) strict accuracy must equal what analyze/scores computes from the sweep alone
    from thaievalkit.analyze import compute_scores

    strict_scores = {(r["model"], r["config"], r["benchmark"]): r
                     for r in compute_scores(scan_results(results), strict=False)}
    for key, row in by.items():
        assert abs(float(row["accuracy_strict"]) - float(strict_scores[key]["accuracy"])) < 1e-9

    # (2) verified single reading: m1/C01 recovers item1 -> 1.0; m2/C01 recovers item0 -> 1.0
    assert by[("m1", "C01", "thai_exam")]["accuracy_strict"] == 0.5
    assert by[("m1", "C01", "thai_exam")]["accuracy_verified_single"] == 1.0
    assert by[("m1", "C01", "thai_exam")]["strict_parser_loss_points"] == 50.0
    assert by[("m2", "C01", "thai_exam")]["accuracy_verified_single"] == 1.0
    # (3) blank and wrong index stay wrong; multi only counts in the multi sensitivity
    assert by[("m1", "C02", "thai_exam")]["accuracy_strict"] == 0.0
    assert by[("m1", "C02", "thai_exam")]["accuracy_verified_single"] == 0.0
    assert by[("m2", "C02", "thai_exam")]["accuracy_verified_single"] == 0.0
    assert by[("m2", "C02", "thai_exam")]["accuracy_verified_multi_gold"] == 0.5
    assert by[("m1", "C02", "thai_exam")]["n_blank"] == 1
    assert by[("m2", "C02", "thai_exam")]["n_multi_gold_correct"] == 1

    # (4) files on disk
    summary = results / "summary"
    for name in ("verified_scores.csv", "verified_effect.csv", "error_taxonomy.csv",
                 "verified_deltas.csv", "verified_ranking.json", "verified_variance.json",
                 "verified_variance_floor.md", "verified_variance_floor.json"):
        assert (summary / name).exists(), name
    eff = {r["label"]: r for r in csv.DictReader((summary / "verified_effect.csv").open(encoding="utf-8"))}
    assert eff["ALL"]["n"] == "8" and eff["ALL"]["n_unparsed"] == "6"
    tax = list(csv.DictReader((summary / "error_taxonomy.csv").open(encoding="utf-8")))
    assert {(r["benchmark"], r["config"]) for r in tax} == {("thai_exam", "C02")} or tax
    json.loads((summary / "verified_ranking.json").read_text(encoding="utf-8"))
