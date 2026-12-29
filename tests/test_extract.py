"""G0: extraction unit tests over tests/fixtures/extract_cases.jsonl (§8).

Covers all 3 levels × 4 symbol sets, plus the required cases: "คำตอบ: ข", "ข้อ ค",
"(ง)", "๑", an English answer, an option-text dump, a refusal, and an empty string.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from thaievalkit.config import SYMBOL_SETS
from thaievalkit.extract import extract

FIXTURE = Path(__file__).parent / "fixtures" / "extract_cases.jsonl"


def _load_cases() -> list[dict]:
    cases = []
    with FIXTURE.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


CASES = _load_cases()
LEVELS = ("strict", "thai_aware", "lenient")


def _ids(cases: list[dict]) -> list[str]:
    return [c["case"] for c in cases]


@pytest.mark.parametrize("case", CASES, ids=_ids(CASES))
def test_extract_case(case: dict) -> None:
    res = extract(
        case["raw"],
        case["symbol_set"],
        case["level"],
        n_options=case.get("n_options"),
        options=case.get("options"),
    )
    assert res.index == case["expect_index"], f"{case['case']}: {res}"
    assert res.method == case["expect_method"], f"{case['case']}: {res}"
    assert res.parse_ok is case["expect_parse_ok"], f"{case['case']}: {res}"
    # parse_ok and index must agree
    assert res.parse_ok == (res.index is not None)


def test_fixture_covers_all_levels_x_symbol_sets() -> None:
    pairs = {(c["level"], c["symbol_set"]) for c in CASES}
    missing = [
        (lvl, sym) for lvl in LEVELS for sym in SYMBOL_SETS if (lvl, sym) not in pairs
    ]
    assert not missing, f"fixture missing (level, symbol_set) pairs: {missing}"


def test_fixture_covers_required_cases() -> None:
    by_name = {c["case"]: c for c in CASES}
    assert len(CASES) >= 40, f"expected ~40 hand-written cases, got {len(CASES)}"
    # the explicitly required raw strings
    required_raws = ["คำตอบ: ข", "ข้อ ค", "(ง)", "๑"]
    raws = {c["raw"] for c in CASES}
    for r in required_raws:
        assert r in raws, f"required case {r!r} missing from fixture"
    methods = {c["expect_method"] for c in CASES}
    assert {"symbol_exact", "thai_phrase", "option_text", "none"} <= methods
    # refusal + empty string cases exist for all three levels
    for lvl in LEVELS:
        lvl_cases = [c for c in CASES if c["level"] == lvl]
        assert any(c["raw"] == "" for c in lvl_cases), f"no empty-string case for {lvl}"
        assert any(c["expect_parse_ok"] is False for c in lvl_cases), f"no refusal case for {lvl}"
    assert "strict_refusal" in by_name and "strict_empty" in by_name


def test_unknown_level_rejected() -> None:
    with pytest.raises(ValueError):
        extract("A", "latin_upper", "nonsense")


def test_unknown_symbol_set_rejected() -> None:
    with pytest.raises(ValueError):
        extract("A", "klingon", "strict")


def test_symbols_truncate_to_n_options() -> None:
    # a 2-option item with a 4-letter symbol set: only A/B are valid
    assert extract("B", "latin_upper", "strict", n_options=2).index == 1
    assert extract("D", "latin_upper", "strict", n_options=2).index is None
