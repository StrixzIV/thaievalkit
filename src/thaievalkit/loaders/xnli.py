"""XNLI Thai loader (§6).

HF: `facebook/xnli` · config `all_languages` · split `test` · 5,010 rows, sample 300 seed 0.
Rows are parallel: `premise["th"]`, `hypothesis["th"]`. `label` 0..2 with names
["entailment", "neutral", "contradiction"] — options are the 3 Thai label strings
from configs/labels.yaml, in label order.
"""

from __future__ import annotations

from ..schema import Item
from . import print_schema, require, sample_indices

BENCHMARK = "xnli"
HF_ID = "facebook/xnli"
HF_CONFIG = "all_languages"
EXPECTED_TEST = 5010
LABEL_ORDER = ["entailment", "neutral", "contradiction"]
FIELDS = ["premise", "hypothesis", "label"]


def _rows(split: str):
    from datasets import load_dataset

    return load_dataset(HF_ID, HF_CONFIG, split=split)


def _lang(field, lang: str, where: str) -> str:
    """Extract one language from a parallel XNLI field."""
    if field is None:
        raise ValueError(f"{where}: field is None")
    if isinstance(field, dict):
        if lang in field and isinstance(field[lang], str):
            return field[lang]
        # TranslationVariableLanguages decodes to {'language': [...], 'translation': [...]}
        langs = field.get("language")
        texts = field.get("translation")
        if langs is not None and texts is not None:
            mapping = dict(zip(langs, texts))
            if lang in mapping:
                return mapping[lang]
    raise ValueError(f"{where}: no {lang!r} text in field {type(field).__name__}")


def _to_item(row: dict, split: str, row_idx: int, labels: dict) -> Item:
    where = f"{BENCHMARK}:{HF_CONFIG}:{split}:{row_idx}"
    require(row, FIELDS, where)
    order = labels["xnli"].get("order") or LABEL_ORDER
    label_map = labels["xnli"]["labels"]
    options = [label_map[name] for name in order]
    label = int(row["label"])
    if not (0 <= label < len(options)):
        raise ValueError(f"{where}: label {label} out of range for {len(options)} classes")
    return Item(
        id=f"{BENCHMARK}:{HF_CONFIG}:{row_idx}",
        benchmark=BENCHMARK,
        context=_lang(row["premise"], "th", where),
        question=_lang(row["hypothesis"], "th", where),
        options=options,
        answer_index=label,
        meta={"split": split, "label_name": order[label], "hf_config": HF_CONFIG},
    )


def load(split: str = "test", n: int | None = None, seed: int = 0,
         labels: dict | None = None) -> list[Item]:
    from ..config import load_labels

    labels = labels or load_labels()
    ds = _rows(split)
    n_rows = len(ds)
    if split == "test" and n_rows != EXPECTED_TEST:
        raise ValueError(f"XNLI test split has {n_rows} rows, expected {EXPECTED_TEST}")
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
