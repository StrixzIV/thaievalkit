"""ThaiEvalKit — a Thai evaluation harness with configurable answer conventions.

v0.1: harness (loaders, prompt rendering, extractors, cached runner, analysis, report).
v0.2: human-verified rescoring of the extraction stress set (`thaievalkit rescore`).
No training, no fine-tuning, no logits scoring.
"""

from __future__ import annotations

__version__ = "0.2.0"

from .config import (  # noqa: F401
    BENCHMARKS,
    PRIMARY_CONFIGS,
    PROMPT_VERSION,
    REFERENCE_CONFIGS,
    SYMBOL_SETS,
    Config,
    config_hash,
    expand_matrix,
    load_configs_by_id,
    load_labels,
    load_matrix,
)
from .extract import extract  # noqa: F401
from .schema import CellResult, ExtractionResult, Item  # noqa: F401

__all__ = [
    "BENCHMARKS",
    "PRIMARY_CONFIGS",
    "PROMPT_VERSION",
    "REFERENCE_CONFIGS",
    "SYMBOL_SETS",
    "CellResult",
    "Config",
    "ExtractionResult",
    "Item",
    "config_hash",
    "expand_matrix",
    "extract",
    "load_configs_by_id",
    "load_labels",
    "load_matrix",
    "__version__",
]
