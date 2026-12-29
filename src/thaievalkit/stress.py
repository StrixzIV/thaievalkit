"""Extraction stress set worksheet (§13, byproduct 2).

Stratified sample: 5 benchmarks × 2 models × 2 configs, plus EVERY parse_ok=False row.
Writes results/stress_set/worksheet.csv with columns:

    item_id, benchmark, raw_output, gold_option_text, proposed_answer_string, verify(y/n)

M (a native speaker) fills `verify` and the correct answer string. Rows left blank are
reported as `unverified`. Never fabricate verification.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

from .config import load_configs_by_id, symbols_for
from .runner import scan_results
from .schema import CellResult

WORKSHEET_COLUMNS = ["item_id", "benchmark", "raw_output", "gold_option_text",
                     "proposed_answer_string", "verify(y/n)"]

# Human-review companion: same rows, same order, but with the item text and a resolved
# proposed option text so a native speaker does not have to look items up by id.
REVIEW_COLUMNS = ["row_key", "item_id", "benchmark", "model_id", "config_id", "context",
                  "question", "options", "raw_output", "proposed_answer_string",
                  "proposed_option_text", "gold_option_text", "verify(y/n)"]


def row_key(item_id: str, raw_output: str) -> str:
    """Stable per-row key: one item_id can appear twice (two models) with different outputs."""
    return hashlib.sha1(f"{item_id}\x1f{raw_output}".encode("utf-8")).hexdigest()[:16]


def load_item_index(data_dir: str | Path = "data") -> dict[str, dict]:
    """item_id -> raw item dict, from data/raw/*.jsonl snapshots written by `fetch`."""
    index: dict[str, dict] = {}
    raw_dir = Path(data_dir) / "raw"
    if not raw_dir.exists():
        return index
    for p in sorted(raw_dir.glob("*.jsonl")):
        with p.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    d = json.loads(line)
                    index[d["id"]] = d
    return index


def _proposed_answer(row: CellResult, symbols: list[str]) -> str:
    if row.parsed_index is None:
        return ""
    if 0 <= row.parsed_index < len(symbols):
        return symbols[row.parsed_index]
    return ""


def build_stress_set(results_dir: str | Path = "results",
                     out_dir: str | Path | None = None,
                     data_dir: str | Path = "data",
                     n_target: int = 300, seed: int = 0) -> Path:
    results_dir = Path(results_dir)
    out_dir = Path(out_dir) if out_dir else results_dir / "stress_set"
    out_dir.mkdir(parents=True, exist_ok=True)

    records = scan_results(results_dir)
    if not records:
        raise ValueError(f"no results under {results_dir / 'raw'}")
    configs = load_configs_by_id()
    items = load_item_index(data_dir)

    # every unparsed row is in the stress set
    chosen: list[CellResult] = [r for r in records if not r.parse_ok]
    chosen_keys = {(r.model_id, r.config_id, r.item_id) for r in chosen}
    parsed = [r for r in records if r.parse_ok]

    # stratified: 5 benchmarks × 2 models × 2 configs
    strata: dict[tuple[str, str, str], list[CellResult]] = defaultdict(list)
    for r in parsed:
        strata[(r.benchmark, r.model_id, r.config_id)].append(r)
    benchmarks = sorted({r.benchmark for r in parsed})
    models = sorted({r.model_id for r in parsed})
    cfg_ids = sorted({r.config_id for r in parsed})

    rng = random.Random(seed)
    picks: list[CellResult] = []
    for b in benchmarks:
        for m in models[:2]:
            for c in cfg_ids[:2]:
                pool = strata.get((b, m, c), [])
                if pool:
                    picks.append(rng.choice(pool))

    # fill up to n_target from the remaining parsed rows
    remaining = [r for r in parsed
                 if (r.model_id, r.config_id, r.item_id) not in chosen_keys
                 and r not in picks]
    rng.shuffle(remaining)
    need = max(n_target - len(chosen) - len(picks), 0)
    chosen.extend(picks)
    chosen.extend(remaining[:need])

    seen: set[tuple[str, str, str, str]] = set()
    rows: list[dict] = []
    review_rows: list[dict] = []
    for r in chosen:
        dedupe_key = (r.model_id, r.config_id, r.item_id, r.raw_output)
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        syms = symbols_for(configs[r.config_id].option_symbols, 5)
        item = items.get(r.item_id)
        gold_text = ""
        if item:
            opts = item.get("options") or []
            if 0 <= r.gold_index < len(opts):
                gold_text = opts[r.gold_index]
        proposed = _proposed_answer(r, syms)
        rows.append({
            "item_id": r.item_id,
            "benchmark": r.benchmark,
            "raw_output": r.raw_output,
            "gold_option_text": gold_text,
            "proposed_answer_string": proposed,
            "verify(y/n)": "",
        })
        opts = (item or {}).get("options") or []
        proposed_text = opts[r.parsed_index] if (r.parsed_index is not None
                                                 and 0 <= r.parsed_index < len(opts)) else ""
        review_rows.append({
            "row_key": row_key(r.item_id, r.raw_output),
            "item_id": r.item_id,
            "benchmark": r.benchmark,
            "model_id": r.model_id,
            "config_id": r.config_id,
            "context": (item or {}).get("context") or "",
            "question": (item or {}).get("question") or "",
            "options": " | ".join(f"[{i + 1}] {o}" for i, o in enumerate(opts)),
            "raw_output": r.raw_output,
            "proposed_answer_string": proposed,
            "proposed_option_text": proposed_text,
            "gold_option_text": gold_text,
            "verify(y/n)": "",
        })

    path = out_dir / "worksheet.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=WORKSHEET_COLUMNS)
        w.writeheader()
        for row in rows:
            w.writerow(row)

    review_path = out_dir / "worksheet_review.csv"
    with review_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=REVIEW_COLUMNS)
        w.writeheader()
        for row in review_rows:
            w.writerow(row)

    meta = {
        "n_rows": len(rows),
        "review_file": str(review_path),
        "n_unparsed_rows": sum(1 for r in chosen if not r.parse_ok),
        "n_target": n_target,
        "seed": seed,
        "columns": WORKSHEET_COLUMNS,
        "verification": {
            "protocol": "native speaker fills verify(y/n); blank rows are unverified",
            "verified_by": None,
        },
    }
    (out_dir / "worksheet_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
