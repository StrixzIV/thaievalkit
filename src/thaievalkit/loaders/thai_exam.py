"""ThaiExam loader (§6).

HF: `typhoon-ai/thai_exam` · configs `onet`, `a_level`, `ic`, `tgat`, `tpat1` ·
splits `test` (+ `train` = 5 few-shot examples per config).

`answer` is a lowercase letter a–e mapping to option columns a–e.
Usable test counts: onet 162, a_level 127, ic 95, tgat 65, tpat1 116 = 565.
"""

from __future__ import annotations

from ..schema import Item
from . import print_schema, require

BENCHMARK = "thai_exam"
HF_ID = "typhoon-ai/thai_exam"
CONFIGS = ("onet", "a_level", "ic", "tgat", "tpat1")
EXPECTED_TEST = {"onet": 162, "a_level": 127, "ic": 95, "tgat": 65, "tpat1": 116}
OPTION_COLS = "abcde"
REQUIRED_FIELDS = ["question", "a", "answer"]  # b..e optional only when the exam has 4 options


def _rows(exam_config: str, split: str):
    from datasets import load_dataset

    return load_dataset(HF_ID, exam_config, split=split)


def _to_item(row: dict, exam_config: str, split: str, row_idx: int) -> Item:
    where = f"{BENCHMARK}:{exam_config}:{split}:{row_idx}"
    require(row, REQUIRED_FIELDS, where)
    options = [row[c] for c in OPTION_COLS if row.get(c) not in (None, "")]
    answer = str(row["answer"]).strip().lower()
    if answer not in OPTION_COLS:
        raise ValueError(f"{where}: answer {row['answer']!r} is not a letter a-e")
    answer_index = OPTION_COLS.index(answer)
    if answer_index >= len(options):
        raise ValueError(
            f"{where}: answer {answer!r} -> index {answer_index} but only "
            f"{len(options)} option columns are populated"
        )
    meta = {"split": split, "exam_config": exam_config, "subject": row.get("subject")}
    if "year" in row:
        meta["year"] = row["year"]
    if "no" in row:
        meta["no"] = row["no"]
    return Item(
        id=f"thai_exam:{exam_config}:{row_idx}",
        benchmark=BENCHMARK,
        context=None,
        question=row["question"],
        options=options,
        answer_index=answer_index,
        meta=meta,
    )


def load(split: str = "test", n: int | None = None, seed: int = 0,
         labels: dict | None = None, exam_configs: tuple[str, ...] | None = None) -> list[Item]:
    """Load ThaiExam test items across the 5 exam configs (or `train` for few-shot)."""
    items: list[Item] = []
    total_rows = 0
    for exam_config in (exam_configs or CONFIGS):
        ds = _rows(exam_config, split)
        n_rows = len(ds)
        total_rows += n_rows
        if split == "test" and exam_config in EXPECTED_TEST:
            expected = EXPECTED_TEST[exam_config]
            if n_rows != expected:
                raise ValueError(
                    f"ThaiExam {exam_config} test split has {n_rows} rows, expected {expected}"
                )
        print_schema(BENCHMARK, HF_ID, exam_config, split, n_rows, list(ds.features))
        for i, row in enumerate(ds):
            items.append(_to_item(dict(row), exam_config, split, i))
    if n is not None and n < len(items):
        from . import sample_indices

        keep = set(sample_indices(len(items), n, seed))
        items = [it for i, it in enumerate(items) if i in keep]
    print(f"[schema] {BENCHMARK} total split={split} rows={total_rows} items={len(items)}")
    return items


def load_fewshot(exam_config: str, k: int = 5) -> list[Item]:
    """The `train` split of one exam config (5 few-shot examples, §5/§7)."""
    ds = _rows(exam_config, "train")
    shots = [_to_item(dict(row), exam_config, "train", i) for i, row in enumerate(ds)]
    if len(shots) < k:
        raise ValueError(
            f"ThaiExam {exam_config} train split has {len(shots)} rows, need {k} shots"
        )
    return shots[:k]


def report(split: str = "test") -> dict:
    """Schema/count report without item construction (G1 gate)."""
    out = {"benchmark": BENCHMARK, "hf_id": HF_ID, "split": split, "configs": {}}
    total = 0
    for exam_config in CONFIGS:
        ds = _rows(exam_config, split)
        n_rows = len(ds)
        total += n_rows
        out["configs"][exam_config] = {"rows": n_rows, "fields": list(ds.features)}
        print_schema(BENCHMARK, HF_ID, exam_config, split, n_rows, list(ds.features))
    out["total"] = total
    print(f"[schema] {BENCHMARK} total split={split} rows={total}")
    return out
