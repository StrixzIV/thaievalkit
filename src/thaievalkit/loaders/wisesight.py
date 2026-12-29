"""Wisesight sentiment loader (§6).

HF: `pythainlp/wisesight_sentiment` · split `test` · ≥300 rows, sample 300 seed 0.
Fields: `texts`, `category` (ClassLabel names pos/neu/neg/q).
Options are the 4 Thai class-label strings from labels.yaml in class-label order.
"""

from __future__ import annotations

from ..schema import Item
from . import print_schema, require, sample_indices

BENCHMARK = "wisesight"
HF_ID = "pythainlp/wisesight_sentiment"
HF_CONFIG = "default"
EXPECTED_MIN_TEST = 300
LABEL_ORDER = ["pos", "neu", "neg", "q"]
FIELDS = ["texts", "category"]
REQUIRED = ["texts"]


def _rows(split: str):
    from datasets import load_dataset

    return load_dataset(HF_ID, split=split)


def _label_names(ds) -> list[str]:
    feat = ds.features.get("category")
    names = getattr(feat, "names", None)
    if not names:
        raise ValueError(f"{BENCHMARK}: feature 'category' has no class names: {feat!r}")
    return list(names)


def _to_item(row: dict, split: str, row_idx: int, names: list[str], labels: dict) -> Item:
    where = f"{BENCHMARK}:{HF_CONFIG}:{split}:{row_idx}"
    require(row, REQUIRED, where)
    if "category" not in row or row["category"] is None:
        raise ValueError(f"{where}: missing field 'category'")
    order = labels["wisesight"].get("order") or LABEL_ORDER
    label_map = labels["wisesight"]["labels"]
    # align labels.yaml order with the HF ClassLabel order
    if order != names:
        raise ValueError(
            f"{where}: labels.yaml wisesight order {order} != HF ClassLabel names {names}"
        )
    options = [label_map[name] for name in names]
    category = int(row["category"])
    if not (0 <= category < len(options)):
        raise ValueError(f"{where}: category {category} out of range for {len(options)} classes")
    return Item(
        id=f"{BENCHMARK}:{HF_CONFIG}:{row_idx}",
        benchmark=BENCHMARK,
        context=None,
        question=f"ข้อความต่อไปนี้มีอารมณ์ความรู้สึกในข้อใด\n{row['texts']}",
        options=options,
        answer_index=category,
        meta={"split": split, "category_name": names[category], "hf_config": HF_CONFIG},
    )


def load(split: str = "test", n: int | None = None, seed: int = 0,
         labels: dict | None = None) -> list[Item]:
    from ..config import load_labels

    labels = labels or load_labels()
    ds = _rows(split)
    n_rows = len(ds)
    if split == "test" and n_rows < EXPECTED_MIN_TEST:
        raise ValueError(f"Wisesight test split has {n_rows} rows, expected >= {EXPECTED_MIN_TEST}")
    names = _label_names(ds)
    print_schema(BENCHMARK, HF_ID, HF_CONFIG, split, n_rows, list(ds.features))
    keep = set(sample_indices(n_rows, n, seed))
    items = [_to_item(dict(ds[i]), split, i, names, labels) for i in sorted(keep)]
    print(f"[schema] {BENCHMARK} split={split} rows={n_rows} sampled={len(items)}")
    return items


def report(split: str = "test") -> dict:
    ds = _rows(split)
    n_rows = len(ds)
    print_schema(BENCHMARK, HF_ID, HF_CONFIG, split, n_rows, list(ds.features))
    return {"benchmark": BENCHMARK, "hf_id": HF_ID, "config": HF_CONFIG, "split": split,
            "rows": n_rows, "fields": list(ds.features)}
