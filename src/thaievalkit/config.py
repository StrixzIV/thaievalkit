"""Config loading, symbol sets, Thai-digit transliteration, and config hashing.

The factor matrix lives in `configs/matrix.yaml` (§5); Thai class-label strings in
`configs/labels.yaml` (§6.4); the pinned model list in `configs/models.yaml` (§9).
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, asdict, field
from pathlib import Path

import yaml

# --- constants that are part of the config hash ------------------------------------------

# Bump on ANY prompt-template change: this invalidates the generation cache by design.
PROMPT_VERSION = "0.1.0"

# Deterministic option-order shuffle seed (per item: sha256(SHUFFLE_SEED + item.id)).
SHUFFLE_SEED = "thaievalkit-shuffle-v1"

BENCHMARKS = ("thai_exam", "belebele", "xnli", "xcopa", "wisesight")

# Primary Thai-orthography configs (C01–C08, C12–C15) vs reference configs (C00, C09–C11).
PRIMARY_CONFIGS = ("C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08",
                   "C12", "C13", "C14", "C15")
REFERENCE_CONFIGS = ("C00", "C09", "C10", "C11")

# --- symbol sets (§5) ---------------------------------------------------------------------

SYMBOL_SETS: dict[str, list[str]] = {
    "latin_upper": list("ABCDE"),
    "thai_letters": list("กขคงจ"),          # extend: ฉ ช ซ ฌ ญ if 5 options are not enough
    "thai_digits": list("๑๒๓๔๕"),
    "arabic_digits": list("12345"),
}

_SYMBOL_SET_EXTENDED: dict[str, list[str]] = {
    "latin_upper": list("ABCDEFGHIJ"),
    "thai_letters": list("กขคงจฉชซฌญ"),
    "thai_digits": list("๑๒๓๔๕๖๗๘๙๐"),
    "arabic_digits": list("1234567890"),
}

NUMERIC_SYMBOL_SETS = ("thai_digits", "arabic_digits")

_THAI_DIGITS = "๐๑๒๓๔๕๖๗๘๙"
_ARABIC_DIGITS = "0123456789"
_THAI_TO_ARABIC = str.maketrans(_THAI_DIGITS, _ARABIC_DIGITS)
_ARABIC_TO_THAI = str.maketrans(_ARABIC_DIGITS, _THAI_DIGITS)


def symbols_for(symbol_set: str, n_options: int) -> list[str]:
    """Symbol list truncated to `n_options` (2..5)."""
    if symbol_set not in _SYMBOL_SET_EXTENDED:
        raise ValueError(f"unknown symbol_set: {symbol_set!r}")
    if n_options < 2:
        raise ValueError(f"n_options must be >= 2, got {n_options}")
    return _SYMBOL_SET_EXTENDED[symbol_set][:n_options]


def transliterate(text: str, script: str) -> str:
    """N factor: `as_is` | `arabic` | `thai` — Thai digits ↔ ASCII digits."""
    if text is None:
        return text
    if script == "as_is":
        return text
    if script == "arabic":
        return text.translate(_THAI_TO_ARABIC)
    if script == "thai":
        return text.translate(_ARABIC_TO_THAI)
    raise ValueError(f"unknown numeral_script: {script!r}")


def digits_to_arabic(text: str) -> str:
    return text.translate(_THAI_TO_ARABIC)


def digits_to_thai(text: str) -> str:
    return text.translate(_ARABIC_TO_THAI)


# --- config file discovery & loading -----------------------------------------------------


def find_configs_dir() -> Path:
    """Locate the `configs/` directory: env override, packaged copy, repo checkout, cwd."""
    env = os.environ.get("THAIEVALKIT_CONFIGS")
    if env and Path(env).is_dir():
        return Path(env)
    packaged = Path(__file__).resolve().parent / "configs"
    if (packaged / "matrix.yaml").is_file():
        return packaged
    here = Path(__file__).resolve()
    # repo layout fallback: <root>/src/thaievalkit/config.py -> <root>/configs
    for parent in here.parents:
        candidate = parent / "configs"
        if (candidate / "matrix.yaml").is_file():
            return candidate
    cwd_candidate = Path.cwd() / "configs"
    if (cwd_candidate / "matrix.yaml").is_file():
        return cwd_candidate
    raise FileNotFoundError(
        "configs/matrix.yaml not found; set THAIEVALKIT_CONFIGS to a configs/ directory"
    )


@dataclass(frozen=True)
class Config:
    id: str
    option_symbols: str           # latin_upper | thai_letters | thai_digits | arabic_digits
    numeral_script: str           # as_is | arabic | thai
    extractor: str                # strict | thai_aware | lenient
    thinking: str                 # off | on_th
    instruction: str              # th | en
    shots: int                    # 0 | 5
    order: str                    # natural | shuffled
    role: str = ""                # documentation only, excluded from the hash
    scoring: str = "generate"     # reserved for v0.2 (`logits`); not implemented in v0.1

    @property
    def max_new_tokens(self) -> int:
        """§7: thinking=on_th → 768 tokens; all others → 32."""
        return 768 if self.thinking == "on_th" else 32

    def resolved_dict(self) -> dict:
        """The dict that is hashed: everything except the documentation-only `role`."""
        d = asdict(self)
        d.pop("role", None)
        d["max_new_tokens"] = self.max_new_tokens
        return d

    def to_dict(self) -> dict:
        d = asdict(self)
        d["max_new_tokens"] = self.max_new_tokens
        return d


def load_matrix(path: str | Path | None = None) -> list[Config]:
    """Load and validate the 16-config factor matrix."""
    path = Path(path) if path else find_configs_dir() / "matrix.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = raw["configs"] if isinstance(raw, dict) else raw
    configs: list[Config] = []
    for e in entries:
        e = dict(e)
        e.setdefault("scoring", "generate")
        # YAML 1.1 coerces the bare word `off` to boolean False — normalise it back.
        if e.get("thinking") is False:
            e["thinking"] = "off"
        elif e.get("thinking") is True:
            e["thinking"] = "on_th"
        if e.get("scoring") != "generate":
            raise ValueError(
                f"config {e.get('id')}: scoring={e.get('scoring')!r} is deferred to v0.2"
            )
        cfg = Config(**e)
        _validate_config(cfg)
        configs.append(cfg)
    ids = [c.id for c in configs]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate config ids in matrix.yaml")
    return configs


def _validate_config(cfg: Config) -> None:
    if cfg.option_symbols not in _SYMBOL_SET_EXTENDED:
        raise ValueError(f"{cfg.id}: unknown option_symbols {cfg.option_symbols!r}")
    if cfg.numeral_script not in ("as_is", "arabic", "thai"):
        raise ValueError(f"{cfg.id}: unknown numeral_script {cfg.numeral_script!r}")
    if cfg.extractor not in ("strict", "thai_aware", "lenient"):
        raise ValueError(f"{cfg.id}: unknown extractor {cfg.extractor!r}")
    if cfg.thinking not in ("off", "on_th"):
        raise ValueError(f"{cfg.id}: unknown thinking {cfg.thinking!r}")
    if cfg.instruction not in ("th", "en"):
        raise ValueError(f"{cfg.id}: unknown instruction language {cfg.instruction!r}")
    if cfg.order not in ("natural", "shuffled"):
        raise ValueError(f"{cfg.id}: unknown order {cfg.order!r}")
    if cfg.shots not in (0, 5):
        raise ValueError(f"{cfg.id}: shots must be 0 or 5, got {cfg.shots}")


def load_configs_by_id(path: str | Path | None = None) -> dict[str, Config]:
    return {c.id: c for c in load_matrix(path)}


def load_labels(path: str | Path | None = None) -> dict:
    """Load configs/labels.yaml (Thai class-label strings for XNLI/XCOPA/Wisesight)."""
    path = Path(path) if path else find_configs_dir() / "labels.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_models(path: str | Path | None = None) -> dict:
    path = Path(path) if path else find_configs_dir() / "models.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def labels_text(labels: dict | None = None, path: str | Path | None = None) -> str:
    """Canonical text of labels.yaml that enters the config hash."""
    if path is not None:
        return Path(path).read_text(encoding="utf-8")
    if labels is not None:
        return yaml.safe_dump(labels, allow_unicode=True, sort_keys=True)
    return (find_configs_dir() / "labels.yaml").read_text(encoding="utf-8")


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def config_hash(cfg: Config, labels: dict | None = None,
                labels_path: str | Path | None = None) -> str:
    """sha256 of the resolved config dict + labels.yaml + PROMPT_VERSION (§9)."""
    payload = json.dumps(cfg.resolved_dict(), ensure_ascii=False, sort_keys=True)
    payload += "\n" + labels_text(labels, labels_path) + "\n" + PROMPT_VERSION
    return sha256_hex(payload)


def expand_matrix(configs: list[Config] | None = None,
                  labels: dict | None = None) -> list[dict]:
    """The expanded factor matrix: each config with max_new_tokens + config_hash."""
    configs = configs if configs is not None else load_matrix()
    labels = labels if labels is not None else load_labels()
    out = []
    for cfg in configs:
        d = cfg.to_dict()
        d["config_hash"] = config_hash(cfg, labels)
        out.append(d)
    return out


def subset_path(benchmark: str, subsets_dir: str | Path) -> Path:
    return Path(subsets_dir) / f"{benchmark}.json"


@dataclass
class Subset:
    benchmark: str
    seed: int
    n: int
    ids: list[str] = field(default_factory=list)
