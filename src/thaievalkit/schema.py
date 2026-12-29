"""Core data model for ThaiEvalKit (IMPLEMENTATIONS.md §4).

Three JSON-serialisable dataclasses: Item, ExtractionResult, CellResult.
"""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass, field


@dataclass
class Item:
    """One benchmark item, benchmark-agnostic."""

    id: str                       # stable, unique across all benchmarks
    benchmark: str                # thai_exam | belebele | xnli | xcopa | wisesight
    context: str | None           # passage (Belebele), premise (XNLI/XCOPA)
    question: str                 # question / hypothesis sentence (Thai)
    options: list[str]            # option TEXTS in order; length 2..5
    answer_index: int             # 0-based gold index into options
    meta: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("Item.id must be non-empty")
        if not self.benchmark:
            raise ValueError("Item.benchmark must be non-empty")
        if not (2 <= len(self.options) <= 5):
            raise ValueError(
                f"Item {self.id}: options length must be 2..5, got {len(self.options)}"
            )
        if not (0 <= self.answer_index < len(self.options)):
            raise ValueError(
                f"Item {self.id}: answer_index {self.answer_index} out of range "
                f"for {len(self.options)} options"
            )

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True)

    @classmethod
    def from_dict(cls, d: dict) -> "Item":
        return cls(
            id=d["id"],
            benchmark=d["benchmark"],
            context=d.get("context"),
            question=d["question"],
            options=list(d["options"]),
            answer_index=int(d["answer_index"]),
            meta=dict(d.get("meta") or {}),
        )


@dataclass
class ExtractionResult:
    """Result of parsing one model output into an option index."""

    index: int | None             # parsed option index, None = unparseable
    method: str                   # symbol_exact | thai_phrase | option_text | none
    parse_ok: bool
    reason: str | None = None     # optional diagnostic (never persisted to CellResult)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


@dataclass
class CellResult:
    """One line of a results jsonl (IMPLEMENTATIONS.md §4/§9)."""

    key: str                      # sha256 cache key
    model_id: str
    config_id: str                # "C00" .. "C15"
    benchmark: str
    item_id: str
    prompt_hash: str
    raw_output: str
    parsed_index: int | None
    parse_ok: bool
    method: str
    gold_index: int
    correct: bool
    n_prompt_tokens: int
    n_output_tokens: int
    shots_applied: int = 0        # §5: `shots=5` applies to ThaiExam only; others tagged 0

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True)

    @classmethod
    def from_dict(cls, d: dict) -> "CellResult":
        return cls(
            key=d["key"],
            model_id=d["model_id"],
            config_id=d["config_id"],
            benchmark=d["benchmark"],
            item_id=d["item_id"],
            prompt_hash=d["prompt_hash"],
            raw_output=d["raw_output"],
            parsed_index=d.get("parsed_index"),
            parse_ok=bool(d["parse_ok"]),
            method=d["method"],
            gold_index=int(d["gold_index"]),
            correct=bool(d["correct"]),
            n_prompt_tokens=int(d.get("n_prompt_tokens", 0)),
            n_output_tokens=int(d.get("n_output_tokens", 0)),
            shots_applied=int(d.get("shots_applied", 0)),
        )
