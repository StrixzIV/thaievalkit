"""Config matrix, symbol sets, transliteration and hashing (§5, §9)."""

from __future__ import annotations

import pytest

from thaievalkit.config import (
    PRIMARY_CONFIGS,
    PROMPT_VERSION,
    REFERENCE_CONFIGS,
    SYMBOL_SETS,
    config_hash,
    expand_matrix,
    load_configs_by_id,
    load_labels,
    load_matrix,
    symbols_for,
    transliterate,
)


def test_matrix_has_16_configs_with_expected_ids() -> None:
    configs = load_matrix()
    assert [c.id for c in configs] == [f"C{i:02d}" for i in range(16)]
    assert set(PRIMARY_CONFIGS) | set(REFERENCE_CONFIGS) == {c.id for c in configs}
    assert not (set(PRIMARY_CONFIGS) & set(REFERENCE_CONFIGS))


def test_matrix_rows_match_contract() -> None:
    cfg = load_configs_by_id()
    # C00 reference
    assert (cfg["C00"].option_symbols, cfg["C00"].extractor, cfg["C00"].instruction) == (
        "latin_upper", "strict", "th")
    # OFAT O
    assert cfg["C01"].option_symbols == "thai_letters"
    assert cfg["C02"].option_symbols == "thai_digits"
    assert cfg["C03"].option_symbols == "arabic_digits"
    # OFAT N
    assert cfg["C04"].numeral_script == "arabic"
    assert cfg["C05"].numeral_script == "thai"
    # OFAT E
    assert cfg["C06"].extractor == "thai_aware"
    assert cfg["C07"].extractor == "lenient"
    # OFAT T
    assert cfg["C08"].thinking == "on_th" and cfg["C08"].max_new_tokens == 768
    assert cfg["C00"].max_new_tokens == 32
    # reference factors
    assert cfg["C09"].instruction == "en"
    assert cfg["C10"].shots == 5
    assert cfg["C11"].order == "shuffled"
    # corners
    assert cfg["C12"].extractor == "thai_aware" and cfg["C12"].numeral_script == "arabic"
    assert cfg["C13"].option_symbols == "thai_letters" and cfg["C13"].numeral_script == "thai"
    assert cfg["C14"].option_symbols == "thai_digits" and cfg["C14"].extractor == "thai_aware"
    assert cfg["C15"].option_symbols == "thai_digits" and cfg["C15"].extractor == "strict"


def test_symbol_sets_are_five_symbols_and_truncate() -> None:
    assert SYMBOL_SETS["latin_upper"] == list("ABCDE")
    assert SYMBOL_SETS["thai_letters"] == list("กขคงจ")
    assert SYMBOL_SETS["thai_digits"] == list("๑๒๓๔๕")
    assert SYMBOL_SETS["arabic_digits"] == list("12345")
    for name in SYMBOL_SETS:
        assert len(symbols_for(name, 2)) == 2
        assert len(symbols_for(name, 4)) == 4
        assert len(symbols_for(name, 5)) == 5


def test_transliteration() -> None:
    assert transliterate("๑๒๓ ข้อ 4", "as_is") == "๑๒๓ ข้อ 4"
    assert transliterate("๑๒๓ ข้อ 4", "arabic") == "123 ข้อ 4"
    assert transliterate("๑๒๓ ข้อ 4", "thai") == "๑๒๓ ข้อ ๔"
    assert transliterate("ไม่มีตัวเลข", "arabic") == "ไม่มีตัวเลข"
    with pytest.raises(ValueError):
        transliterate("x", "roman")


def test_config_hash_is_stable_and_sensitive() -> None:
    cfg = load_configs_by_id()["C00"]
    h1 = config_hash(cfg)
    h2 = config_hash(cfg)
    assert h1 == h2 and len(h1) == 64
    # a different config has a different hash
    assert config_hash(load_configs_by_id()["C01"]) != h1
    # labels enter the hash
    labels = load_labels()
    labels2 = {**labels, "xnli": {"order": ["entailment", "neutral", "contradiction"],
                                  "labels": {**labels["xnli"]["labels"], "neutral": "อื่น"}}}
    assert config_hash(cfg, labels=labels2) != h1


def test_expanded_matrix_has_hashes_and_max_tokens() -> None:
    rows = expand_matrix()
    assert len(rows) == 16
    for r in rows:
        assert len(r["config_hash"]) == 64
        assert r["max_new_tokens"] == (768 if r["thinking"] == "on_th" else 32)
        assert r["scoring"] == "generate"


def test_prompt_version_constant() -> None:
    assert PROMPT_VERSION == "0.1.0"
