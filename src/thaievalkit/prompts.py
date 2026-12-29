"""Prompt rendering (§7).

    render(item, cfg, shots=None) -> str

Layout:
    {instruction}\n\n{shots_block}{context_block}{question}\n\n{options_block}\n\n{answer_format}

The N factor (numeral script) is applied to *question, context and option text only*;
the option symbol set is the O factor's job.
"""

from __future__ import annotations

import dataclasses
import hashlib
import random

from .config import SHUFFLE_SEED, Config, sha256_hex, symbols_for, transliterate
from .schema import Item

INSTRUCTIONS = {
    "th": "จงตอบคำถามต่อไปนี้โดยเลือกข้อที่ถูกต้องที่สุด",
    "en": "Answer the following question by choosing the best option.",
}

ANSWER_FORMATS = {
    "th": "ตอบด้วยตัวอักษรของข้อเท่านั้น",
    "en": "Answer with the option letter only.",
}

THINKING_SUFFIX = 'ให้เหตุผลสั้น ๆ ก่อน แล้วสรุปคำตอบในรูปแบบ "คำตอบ: X"'


def _shuffle_permutation(item: Item) -> list[int]:
    """Deterministic per-item option permutation: seed = sha256(SHUFFLE_SEED + item.id)."""
    digest = hashlib.sha256(f"{SHUFFLE_SEED}{item.id}".encode("utf-8")).hexdigest()
    rng = random.Random(int(digest, 16))
    perm = list(range(len(item.options)))
    rng.shuffle(perm)
    return perm


def prepare(item: Item, cfg: Config) -> dict:
    """Apply the N (numeral) and order factors to an item.

    Returns a dict with: context, question, options, answer_index, symbols, permutation.
    The permutation (list of original option indices in rendered order) is recorded in
    `meta` on the returned copy so a shuffled run is always auditable.
    """
    context = transliterate(item.context, cfg.numeral_script) if item.context else item.context
    question = transliterate(item.question, cfg.numeral_script)
    options = [transliterate(o, cfg.numeral_script) for o in item.options]
    symbols = symbols_for(cfg.option_symbols, len(options))
    answer_index = item.answer_index
    permutation = list(range(len(options)))
    if cfg.order == "shuffled":
        permutation = _shuffle_permutation(item)
        options = [options[i] for i in permutation]
        answer_index = permutation.index(item.answer_index)
    return {
        "context": context,
        "question": question,
        "options": options,
        "answer_index": answer_index,
        "symbols": symbols,
        "permutation": permutation,
    }


def _options_block(options: list[str], symbols: list[str]) -> str:
    return "\n".join(f"{sym}. {opt}" for sym, opt in zip(symbols, options))


def _render_context(context: str | None) -> str:
    return f"{context}\n\n" if context else ""


def render(item: Item, cfg: Config, shots: list[Item] | None = None) -> str:
    """Render one prompt for `item` under `cfg`.

    `shots` is the few-shot example list (already selected by the caller: ThaiExam
    `train` split, 5 items). Shots are rendered with the same symbol set and numeral
    script, natural option order, and their answer as a bare symbol.
    """
    p = prepare(item, cfg)

    shots_block = ""
    if shots:
        rendered_shots = []
        # Shots keep natural option order; the `order` factor applies to the query item.
        shot_cfg = dataclasses.replace(cfg, order="natural")
        for shot in shots:
            ps = prepare(shot, shot_cfg)
            rendered_shots.append(
                f"{_render_context(ps['context'])}{ps['question']}\n\n"
                f"{_options_block(ps['options'], ps['symbols'])}\n\n"
                f"{ps['symbols'][ps['answer_index']]}\n\n"
            )
        shots_block = "".join(rendered_shots)

    answer_format = ANSWER_FORMATS[cfg.instruction]
    if cfg.thinking == "on_th":
        answer_format = f"{answer_format} {THINKING_SUFFIX}"

    return (
        f"{INSTRUCTIONS[cfg.instruction]}\n\n"
        f"{shots_block}"
        f"{_render_context(p['context'])}"
        f"{p['question']}\n\n"
        f"{_options_block(p['options'], p['symbols'])}\n\n"
        f"{answer_format}"
    )


def prompt_hash(prompt: str) -> str:
    return sha256_hex(prompt)


def messages(prompt: str) -> list[dict]:
    """§7 message format: a single user turn."""
    return [{"role": "user", "content": prompt}]
