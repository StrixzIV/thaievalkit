"""Prompt rendering: layout, symbol/numeral factors, shuffling, shots, thinking (§7)."""

from __future__ import annotations

from thaievalkit.config import load_configs_by_id
from thaievalkit.prompts import (
    ANSWER_FORMATS,
    INSTRUCTIONS,
    THINKING_SUFFIX,
    render,
)
from thaievalkit.schema import Item

CFG = load_configs_by_id()


def _item(answer_index: int = 1, n_options: int = 4, ctx: str | None = None,
          item_id: str = "thai_exam:onet:0") -> Item:
    return Item(
        id=item_id,
        benchmark="thai_exam",
        context=ctx,
        question="ข้อใดถูกต้อง",
        options=[f"ตัวเลือก{i + 1}" for i in range(n_options)],
        answer_index=answer_index,
    )


def test_layout_th_reference() -> None:
    prompt = render(_item(), CFG["C00"])
    lines = prompt.split("\n")
    assert lines[0] == INSTRUCTIONS["th"]
    assert prompt.endswith(ANSWER_FORMATS["th"])
    assert "\n\n" in prompt
    # option lines: "A. ตัวเลือก1"
    assert "A. ตัวเลือก1" in prompt
    assert "D. ตัวเลือก4" in prompt


def test_context_block_only_when_present() -> None:
    no_ctx = render(_item(), CFG["C00"])
    with_ctx = render(_item(ctx="ข้อความอ้างอิง"), CFG["C00"])
    assert "ข้อความอ้างอิง" not in no_ctx
    assert "ข้อความอ้างอิง\n\n" in with_ctx


def test_instruction_language_en() -> None:
    prompt = render(_item(), CFG["C09"])
    assert prompt.startswith(INSTRUCTIONS["en"])
    assert prompt.endswith(ANSWER_FORMATS["en"])


def test_symbol_sets_render() -> None:
    assert "ก. ตัวเลือก1" in render(_item(), CFG["C01"])
    assert "๑. ตัวเลือก1" in render(_item(), CFG["C02"])
    assert "1. ตัวเลือก1" in render(_item(), CFG["C03"])
    assert "ง. ตัวเลือก4" in render(_item(), CFG["C01"])


def test_numeral_transliteration_touches_text_not_symbols() -> None:
    item = Item(id="thai_exam:onet:5", benchmark="thai_exam", context="ปี ๒๕๖๕",
                question="มีกี่ข้อ", options=["๑ ข้อ", "๒ ข้อ"], answer_index=0)
    arabic = render(item, CFG["C04"])
    thai = render(item, CFG["C05"])
    assert "ปี 2565" in arabic and "1 ข้อ" in arabic and "2 ข้อ" in arabic
    assert "A. 1 ข้อ" in arabic
    assert "ปี ๒๕๖๕" in thai and "๑ ข้อ" in thai
    assert "A. ๑ ข้อ" in thai  # C05 keeps latin_upper symbols; N touches text only


def test_numeral_transliteration_with_thai_digit_symbols() -> None:
    item = Item(id="thai_exam:onet:6", benchmark="thai_exam", context=None,
                question="ปี ๒๕๖๕ มีอะไร", options=["ก", "ข"], answer_index=1)
    prompt = render(item, CFG["C15"])  # thai_digits + arabic
    assert "ปี 2565" in prompt
    assert "๑. ก" in prompt and "๒. ข" in prompt


def test_thinking_suffix_and_token_budget() -> None:
    prompt = render(_item(), CFG["C08"])
    assert THINKING_SUFFIX in prompt
    assert CFG["C08"].max_new_tokens == 768
    assert THINKING_SUFFIX not in render(_item(), CFG["C00"])


def test_shuffle_is_deterministic_and_remaps_answer() -> None:
    item = _item(answer_index=1)
    p1 = render(item, CFG["C11"])
    p2 = render(item, CFG["C11"])
    assert p1 == p2
    # the gold option text must still sit at the same rendered position, but the
    # rendered order differs from natural unless the permutation is identity
    from thaievalkit.prompts import prepare

    prep = prepare(item, CFG["C11"])
    assert sorted(prep["permutation"]) == [0, 1, 2, 3]
    assert prep["options"][prep["answer_index"]] == item.options[item.answer_index]
    assert prep["options"] == [item.options[i] for i in prep["permutation"]]


def test_shuffle_differs_across_items() -> None:
    from thaievalkit.prompts import prepare

    perms = {tuple(prepare(_item(item_id=f"thai_exam:onet:{i}"), CFG["C11"])["permutation"])
             for i in range(20)}
    assert len(perms) > 1, "shuffle produced the same permutation for 20 distinct items"


def test_shots_rendered_in_active_symbol_set() -> None:
    shot_item = Item(id="thai_exam:onet:train:0", benchmark="thai_exam", context=None,
                     question="ข้อใดใช้คำถูกต้อง", options=["หนึ่ง", "สอง"], answer_index=1)
    shots = [shot_item] * 5
    prompt = render(_item(), CFG["C10"], shots=shots)
    # each shot ends with its answer as a bare symbol: latin A/B under C10
    assert prompt.count("B\n\n") >= 5
    assert prompt.startswith(INSTRUCTIONS["th"])

    prompt_thai = render(_item(), CFG["C10"], shots=shots)
    # under thai_letters symbols the shot answer would be ข
    cfg_alt = CFG["C01"].__class__(**{**CFG["C10"].__dict__, "option_symbols": "thai_letters"})
    prompt_alt = render(_item(), cfg_alt, shots=shots)
    assert "A\n\n" not in prompt_alt and "ข\n\n" in prompt_alt
    assert prompt_thai != prompt_alt


def test_shuffled_order_does_not_apply_to_shots() -> None:
    """Shots keep natural order; only the query item is shuffled."""
    shot_item = Item(id="thai_exam:onet:train:1", benchmark="thai_exam", context=None,
                     question="คำถามตัวอย่าง", options=["ส้ม", "มะม่วง"], answer_index=0)
    prompt = render(_item(), CFG["C11"], shots=[shot_item])
    assert "1. ส้ม" not in prompt  # C11 uses latin_upper
    assert "A. ส้ม" in prompt and "B. มะม่วง" in prompt
