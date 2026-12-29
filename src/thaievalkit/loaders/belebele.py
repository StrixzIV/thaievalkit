"""Belebele Thai loader (§6).

HF: `facebook/belebele` · config `tha_Thai` · split `test` · 900 rows, sample 300 seed 0.
`correct_answer_num` is a STRING "1".."4" → int(x) - 1.
"""

from __future__ import annotations

from ..schema import Item
from . import print_schema, require, sample_indices

BENCHMARK = "belebele"
HF_ID = "facebook/belebele"
HF_CONFIG = "tha_Thai"
EXPECTED_TEST = 900
FIELDS = ["flores_passage", "question", "mc_answer1", "mc_answer2",
          "mc_answer3", "mc_answer4", "correct_answer_num"]


def _rows(split: str):
    from datasets import load_dataset

    return load_dataset(HF_ID, HF_CONFIG, split=split)


def _to_item(row: dict, split: str, row_idx: int) -> Item:
    where = f"{BENCHMARK}:{HF_CONFIG}:{split}:{row_idx}"
    require(row, FIELDS, where)
    options = [row[f"mc_answer{i}"] for i in range(1, 5)]
    gold_raw = str(row["correct_answer_num"]).strip()
    if gold_raw not in {"1", "2", "3", "4"}:
        raise ValueError(f"{where}: correct_answer_num {gold_raw!r} not in 1..4")
    return Item(
        id=f"{BENCHMARK}:{HF_CONFIG}:{row_idx}",
        benchmark=BENCHMARK,
        context=row["flores_passage"],
        question=row["question"],
        options=options,
        answer_index=int(gold_raw) - 1,
        meta={"split": split, "dialect": row.get("dialect"), "hf_config": HF_CONFIG},
    )


def load(split: str = "test", n: int | None = None, seed: int = 0,
         labels: dict | None = None) -> list[Item]:
    ds = _rows(split)
    n_rows = len(ds)
    if split == "test" and n_rows != EXPECTED_TEST:
        raise ValueError(f"Belebele {HF_CONFIG} test split has {n_rows} rows, expected {EXPECTED_TEST}")
    print_schema(BENCHMARK, HF_ID, HF_CONFIG, split, n_rows, list(ds.features))
    keep = set(sample_indices(n_rows, n, seed))
    items = [_to_item(dict(row), split, i) for i, row in enumerate(ds) if i in keep]
    print(f"[schema] {BENCHMARK} split={split} rows={n_rows} sampled={len(items)}")
    return items


def report(split: str = "test") -> dict:
    ds = _rows(split)
    n_rows = len(ds)
    print_schema(BENCHMARK, HF_ID, HF_CONFIG, split, n_rows, list(ds.features))
    return {"benchmark": BENCHMARK, "hf_id": HF_ID, "config": HF_CONFIG, "split": split,
            "rows": n_rows, "fields": list(ds.features)}
