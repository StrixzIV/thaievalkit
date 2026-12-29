"""XCOPA Thai loader (§6).

HF: `cambridgeltl/xcopa` · config `th` · split `test` · 500 rows.
Fields: premise, choice1, choice2, question ("cause" | "effect"), label 0/1.
The English `question` word is rendered as a Thai question sentence from labels.yaml.
"""

from __future__ import annotations

from ..schema import Item
from . import print_schema, require, sample_indices

BENCHMARK = "xcopa"
HF_ID = "cambridgeltl/xcopa"
HF_CONFIG = "th"
EXPECTED_TEST = 500
FIELDS = ["premise", "choice1", "choice2", "question", "label"]


def _rows(split: str):
    from datasets import load_dataset

    return load_dataset(HF_ID, HF_CONFIG, split=split)


def _to_item(row: dict, split: str, row_idx: int, labels: dict) -> Item:
    where = f"{BENCHMARK}:{HF_CONFIG}:{split}:{row_idx}"
    require(row, FIELDS, where)
    q_word = str(row["question"]).strip()
    questions = labels["xcopa"]["questions"]
    if q_word not in questions:
        raise ValueError(f"{where}: unknown xcopa question {q_word!r} (expected {list(questions)})")
    label = int(row["label"])
    if label not in (0, 1):
        raise ValueError(f"{where}: label {label} not in 0/1")
    return Item(
        id=f"{BENCHMARK}:{HF_CONFIG}:{row_idx}",
        benchmark=BENCHMARK,
        context=row["premise"],
        question=questions[q_word],
        options=[row["choice1"], row["choice2"]],
        answer_index=label,
        meta={"split": split, "question_type": q_word, "hf_config": HF_CONFIG},
    )


def load(split: str = "test", n: int | None = None, seed: int = 0,
         labels: dict | None = None) -> list[Item]:
    from ..config import load_labels

    labels = labels or load_labels()
    ds = _rows(split)
    n_rows = len(ds)
    if split == "test" and n_rows != EXPECTED_TEST:
        raise ValueError(f"XCOPA th test split has {n_rows} rows, expected {EXPECTED_TEST}")
    print_schema(BENCHMARK, HF_ID, HF_CONFIG, split, n_rows, list(ds.features))
    keep = set(sample_indices(n_rows, n, seed))
    items = [_to_item(dict(ds[i]), split, i, labels) for i in sorted(keep)]
    print(f"[schema] {BENCHMARK} split={split} rows={n_rows} sampled={len(items)}")
    return items


def report(split: str = "test") -> dict:
    ds = _rows(split)
    n_rows = len(ds)
    print_schema(BENCHMARK, HF_ID, HF_CONFIG, split, n_rows, list(ds.features))
    return {"benchmark": BENCHMARK, "hf_id": HF_ID, "config": HF_CONFIG, "split": split,
            "rows": n_rows, "fields": list(ds.features)}
