"""Benchmark loaders (§6).

Every loader module exposes:

    load(split="test", n=None, seed=0, labels=None) -> list[Item]

and prints a one-line schema report; a missing field raises loudly.

Sampling is `random.Random(seed).sample(indices, n)` sorted, so every model sees the
exact same items for a given (benchmark, seed, n).
"""

from __future__ import annotations

import random

BENCHMARK_MODULES = {
    "thai_exam": "thai_exam",
    "belebele": "belebele",
    "xnli": "xnli",
    "xcopa": "xcopa",
    "wisesight": "wisesight",
}

# G1 gate: expected usable item counts (IMPLEMENTATIONS.md §6).
EXPECTED_COUNTS = {
    "thai_exam": 565,   # 162 + 127 + 95 + 65 + 116 across the 5 configs
    "belebele": 900,
    "xnli": 5010,
    "xcopa": 500,
    "wisesight": None,  # >= 300
}


def sample_indices(n_rows: int, n: int | None, seed: int = 0) -> list[int]:
    """Deterministic subset: Random(seed).sample(indices, n), sorted."""
    if n is None or n >= n_rows:
        return list(range(n_rows))
    return sorted(random.Random(seed).sample(range(n_rows), n))


def get_loader(benchmark: str):
    if benchmark not in BENCHMARK_MODULES:
        raise KeyError(f"unknown benchmark: {benchmark!r} (known: {sorted(BENCHMARK_MODULES)})")
    mod = __import__(f"thaievalkit.loaders.{BENCHMARK_MODULES[benchmark]}", fromlist=["load"])
    return mod


def load_benchmark(benchmark: str, split: str = "test", n: int | None = None,
                   seed: int = 0, labels: dict | None = None):
    """Dispatch to the benchmark's loader."""
    from ..config import load_labels

    mod = get_loader(benchmark)
    if labels is None:
        labels = load_labels()
    return mod.load(split=split, n=n, seed=seed, labels=labels)


def require(row: dict, fields: list[str], where: str) -> None:
    """Raise loudly if any expected field is missing or empty."""
    for f in fields:
        if f not in row or row[f] is None or (isinstance(row[f], str) and row[f] == ""):
            raise ValueError(f"{where}: missing field {f!r} (row keys: {sorted(row)})")


def print_schema(benchmark: str, hf_id: str, config: str, split: str,
                 n_rows: int, fields: list[str], extra: str = "") -> None:
    """One-line schema report required by §6."""
    suffix = f" {extra}" if extra else ""
    print(
        f"[schema] {benchmark} hf={hf_id} config={config} split={split} "
        f"rows={n_rows} fields={','.join(fields)}{suffix}"
    )
