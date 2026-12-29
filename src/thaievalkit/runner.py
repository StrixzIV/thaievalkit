"""Inference runner + generation cache (§9).

- Engine: vLLM (bf16, temperature 0, top_p 1, seed 0, n=1) with a transformers fallback
  for single-item smoke tests.
- Cache key: sha256(model_id + model_revision + config_hash + prompt_hash + sampling_json).
- Layout: results/raw/{model_slug}/{config_id}/{benchmark}.jsonl — one CellResult per line.
- Resume is idempotent: existing keys are skipped; duplicate keys are asserted away.
- Manifest: results/manifest.json.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .config import (
    Config,
    config_hash,
    expand_matrix,
    find_configs_dir,
    load_configs_by_id,
    load_labels,
    sha256_hex,
    subset_path,
)
from .extract import extract
from .prompts import messages, prepare, prompt_hash, render
from .schema import CellResult, Item

DEFAULTS = {
    "dtype": "bfloat16",
    "max_model_len": 4096,
    "gpu_memory_utilization": 0.90,
}

SUBSET_N = {"belebele": 300, "xnli": 300, "wisesight": 300}


# --- caches, keys, manifest --------------------------------------------------------------


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def model_slug(model_id: str) -> str:
    return model_id.replace("/", "__")


def sampling_json(max_new_tokens: int) -> str:
    return json.dumps(
        {"temperature": 0.0, "top_p": 1.0, "seed": 0, "max_tokens": max_new_tokens, "n": 1},
        sort_keys=True,
    )


def cache_key(model_id: str, model_revision: str, cfg_hash: str,
              prompt_hash_value: str, max_new_tokens: int) -> str:
    payload = "|".join(
        [model_id, model_revision or "", cfg_hash, prompt_hash_value,
         sampling_json(max_new_tokens)]
    )
    return sha256_hex(payload)


def raw_path(results_dir: str | Path, model_id: str, config_id: str, benchmark: str) -> Path:
    return Path(results_dir) / "raw" / model_slug(model_id) / config_id / f"{benchmark}.jsonl"


def read_cell(path: str | Path) -> list[CellResult]:
    p = Path(path)
    if not p.exists():
        return []
    out = []
    with p.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(CellResult.from_dict(json.loads(line)))
    return out


def existing_keys(path: str | Path) -> set[str]:
    return {r.key for r in read_cell(path)}


def scan_results(results_dir: str | Path) -> list[CellResult]:
    """All CellResult rows under results/raw/**/*.jsonl, in file order."""
    root = Path(results_dir) / "raw"
    records: list[CellResult] = []
    if not root.exists():
        return records
    for p in sorted(root.rglob("*.jsonl")):
        records.extend(read_cell(p))
    return records


def assert_unique_keys(results_dir: str | Path) -> None:
    """Resume must be idempotent: no duplicate cache keys anywhere under results/raw."""
    root = Path(results_dir) / "raw"
    if not root.exists():
        return
    for p in sorted(root.rglob("*.jsonl")):
        seen: set[str] = set()
        for r in read_cell(p):
            if r.key in seen:
                raise AssertionError(f"duplicate cache key {r.key} in {p}")
            seen.add(r.key)


def get_git_sha(start: Path | None = None) -> str:
    start = start or find_configs_dir().parent
    try:
        sha = subprocess.check_output(
            ["git", "-C", str(start), "rev-parse", "HEAD"], stderr=subprocess.DEVNULL
        ).decode().strip()
        return sha
    except Exception:
        return "unknown"


def _versions() -> dict:
    info = {"python": sys.version.split()[0], "platform": platform.platform()}
    for mod in ("torch", "transformers", "vllm", "datasets"):
        try:
            m = __import__(mod)
            info[f"{mod}_version"] = getattr(m, "__version__", "unknown")
        except Exception:
            info[f"{mod}_version"] = None
    return info


def _gpu_name() -> str:
    try:
        import torch

        if torch.cuda.is_available():
            return torch.cuda.get_device_name(0)
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "apple-mps"
    except Exception:
        pass
    return "cpu"


def manifest_path(results_dir: str | Path) -> Path:
    return Path(results_dir) / "manifest.json"


def load_manifest(results_dir: str | Path) -> dict:
    p = manifest_path(results_dir)
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}


def save_manifest(results_dir: str | Path, manifest: dict) -> Path:
    p = manifest_path(results_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                 encoding="utf-8")
    return p


def update_manifest(results_dir: str | Path, **fields) -> dict:
    """Merge fields into results/manifest.json (nested dicts merge one level)."""
    m = load_manifest(results_dir)
    for k, v in fields.items():
        if isinstance(v, dict) and isinstance(m.get(k), dict):
            m[k].update(v)
        else:
            m[k] = v
    save_manifest(results_dir, m)
    return m


def cell_stats(results_dir: str | Path, results: list[CellResult] | None = None) -> dict:
    """Per-(model, config, benchmark) counts for the manifest."""
    results = results if results is not None else scan_results(results_dir)
    cells: dict[str, dict] = {}
    for r in results:
        k = f"{model_slug(r.model_id)}/{r.config_id}/{r.benchmark}"
        c = cells.setdefault(k, {"n": 0, "n_correct": 0, "n_parse_ok": 0})
        c["n"] += 1
        c["n_correct"] += int(r.correct)
        c["n_parse_ok"] += int(r.parse_ok)
    for c in cells.values():
        c["accuracy"] = round(c["n_correct"] / c["n"], 6) if c["n"] else None
        c["parse_ok_rate"] = round(c["n_parse_ok"] / c["n"], 6) if c["n"] else None
    return cells


# --- subsets -----------------------------------------------------------------------------


def load_subset(benchmark: str, data_dir: str | Path = "data") -> dict | None:
    p = subset_path(benchmark, Path(data_dir) / "subsets")
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return None


def load_subset_in(benchmark: str, subsets_dir: str | Path) -> dict | None:
    """Load data/subsets/{benchmark}.json given the subsets directory itself."""
    p = subset_path(benchmark, subsets_dir)
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return None


def filter_to_subset(items: list[Item], subset: dict | None) -> list[Item]:
    """Keep exactly the ids recorded in the subset file, in subset order."""
    if not subset:
        return items
    by_id = {it.id: it for it in items}
    missing = [i for i in subset["ids"] if i not in by_id]
    if missing:
        raise ValueError(f"subset ids missing from loaded items: {missing[:5]}... ({len(missing)})")
    return [by_id[i] for i in subset["ids"]]


def write_subset(benchmark: str, ids: list[str], seed: int, out_dir: str | Path) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    p = subset_path(benchmark, out)
    p.write_text(
        json.dumps({"benchmark": benchmark, "seed": seed, "n": len(ids), "ids": ids},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return p


# --- engines -----------------------------------------------------------------------------


@dataclass
class Generation:
    text: str
    prompt_tokens: int
    output_tokens: int


def _require_chat_template(tokenizer, model_id: str) -> None:
    template = getattr(tokenizer, "chat_template", None)
    if not template:
        raise ValueError(
            f"model {model_id} has no chat template; refusing it (only instruct variants "
            "are in the model list, §7)"
        )


class Engine:
    name = "base"
    tokenizer = None

    def generate(self, prompts: list[str], max_new_tokens: int) -> list[Generation]:
        raise NotImplementedError

    def close(self) -> None:
        pass


class VLLMEngine(Engine):
    """vLLM engine: bf16, temperature 0, seed 0, n=1 (§9)."""

    name = "vllm"

    def __init__(self, model_id: str, revision: str | None = None, dtype: str = "bfloat16",
                 max_model_len: int = 4096, gpu_memory_utilization: float = 0.90):
        from vllm import LLM, SamplingParams

        self._SamplingParams = SamplingParams
        self.model_id = model_id
        self.llm = LLM(
            model=model_id,
            revision=revision,
            dtype=dtype,
            max_model_len=max_model_len,
            gpu_memory_utilization=gpu_memory_utilization,
        )
        self.tokenizer = self.llm.get_tokenizer()
        _require_chat_template(self.tokenizer, model_id)

    def generate(self, prompts: list[str], max_new_tokens: int) -> list[Generation]:
        chat = [
            self.tokenizer.apply_chat_template(
                messages(p), add_generation_prompt=True, tokenize=False
            )
            for p in prompts
        ]
        params = self._SamplingParams(
            temperature=0.0, top_p=1.0, seed=0, max_tokens=max_new_tokens, n=1
        )
        outs = self.llm.generate(chat, params)
        return [
            Generation(
                text=o.outputs[0].text,
                prompt_tokens=len(o.prompt_token_ids or []),
                output_tokens=len(o.outputs[0].token_ids or []),
            )
            for o in outs
        ]


class TransformersEngine(Engine):
    """transformers fallback — allowed for a single-item smoke test only (§9)."""

    name = "transformers"

    def __init__(self, model_id: str, revision: str | None = None, dtype: str = "bfloat16",
                 device: str | None = None, max_model_len: int = 4096):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_id = model_id
        self.max_model_len = max_model_len
        self.device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
        _require_chat_template(self.tokenizer, model_id)
        torch_dtype = getattr(torch, dtype)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id, revision=revision, torch_dtype=torch_dtype
        )
        self.model.to(self.device)
        self.model.eval()
        self.torch = torch

    def generate(self, prompts: list[str], max_new_tokens: int) -> list[Generation]:
        torch = self.torch
        torch.manual_seed(0)
        out: list[Generation] = []
        for p in prompts:
            chat = self.tokenizer.apply_chat_template(
                messages(p), add_generation_prompt=True, tokenize=False
            )
            enc = self.tokenizer(chat, add_special_tokens=False, return_tensors="pt")
            ids = enc["input_ids"].to(self.device)
            attention = enc.get("attention_mask")
            attention = attention.to(self.device) if attention is not None else None
            with torch.no_grad():
                gen = self.model.generate(
                    input_ids=ids,
                    attention_mask=attention,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    pad_token_id=self.tokenizer.pad_token_id or self.tokenizer.eos_token_id,
                )
            new_ids = gen[0][ids.shape[1]:]
            text = self.tokenizer.decode(new_ids, skip_special_tokens=True)
            out.append(
                Generation(text=text, prompt_tokens=int(ids.shape[1]),
                           output_tokens=int(new_ids.shape[0]))
            )
        return out


def build_engine(engine: str, model_id: str, revision: str | None, dtype: str = "bfloat16",
                 max_model_len: int = 4096, gpu_memory_utilization: float = 0.90) -> Engine:
    if engine == "vllm":
        return VLLMEngine(model_id, revision=revision, dtype=dtype,
                          max_model_len=max_model_len,
                          gpu_memory_utilization=gpu_memory_utilization)
    if engine == "transformers":
        return TransformersEngine(model_id, revision=revision, dtype=dtype,
                                  max_model_len=max_model_len)
    raise ValueError(f"unknown engine: {engine!r} (vllm | transformers)")


# --- tokenisation probe (§15) ------------------------------------------------------------


def probe_tokenization(tokenizer) -> dict:
    """Record token counts for Thai option letters / numerals / Latin letters (§15).

    A symbol that is >1 token is a *finding* — recorded in the manifest, not hidden.
    """
    probe_chars = list("ABCDE") + list("กขคงจ") + list("๑๒๓๔๕") + list("12345")
    counts: dict[str, int] = {}
    for ch in probe_chars:
        try:
            ids = tokenizer.encode(ch, add_special_tokens=False)
            counts[ch] = len(ids)
        except Exception as exc:  # pragma: no cover - unusual tokenizers
            counts[ch] = -1
            print(f"[tokenizer-probe] {ch!r}: {type(exc).__name__}: {exc}")
    multi = {k: v for k, v in counts.items() if v > 1}
    return {"counts": counts, "multi_token_symbols": multi}


# --- model revision / gated handling -----------------------------------------------------


def resolve_revision(model_id: str, revision: str | None = None) -> str:
    """Pin the HF revision sha (or accept an explicit revision)."""
    if revision and len(revision) == 40:
        return revision
    try:
        from huggingface_hub import HfApi
        info = HfApi().model_info(model_id, revision=revision or "main")
        return getattr(info, "sha", None) or (revision or "main")
    except Exception as exc:
        msg = str(exc)
        if "401" in msg or "403" in msg or "gated" in msg.lower() or "GatedRepo" in msg:
            raise PermissionError(f"SKIPPED: license ({model_id}: {msg})") from exc
        print(f"[revision] could not resolve revision for {model_id}: {exc}")
        return revision or "main"


# --- the run loop ------------------------------------------------------------------------


def _fewshot_for(item: Item, cfg: Config, cache: dict) -> list[Item] | None:
    """Few-shot examples for ThaiExam (config-scoped); other benchmarks fall back to 0."""
    if cfg.shots == 0 or item.benchmark != "thai_exam":
        return None
    exam_config = item.meta.get("exam_config")
    if not exam_config:
        raise ValueError(f"{item.id}: thai_exam item has no exam_config in meta")
    key = (exam_config, cfg.shots)
    if key not in cache:
        from .loaders import thai_exam

        cache[key] = thai_exam.load_fewshot(exam_config, cfg.shots)
    return cache[key]


def run(
    model_id: str,
    config_ids: Iterable[str] | None = None,
    benchmarks: Iterable[str] | None = None,
    results_dir: str | Path = "results",
    data_dir: str | Path = "data",
    limit: int | None = None,
    engine: str = "vllm",
    dtype: str = "bfloat16",
    max_model_len: int = 4096,
    gpu_memory_utilization: float = 0.90,
    revision: str | None = None,
    seed: int = 0,
    labels: dict | None = None,
    log=print,
) -> dict:
    """Run (model × config × benchmark) cells, caching every generation to disk."""
    from .config import BENCHMARKS as ALL_BENCHMARKS

    labels = labels or load_labels()
    configs_by_id = load_configs_by_id()
    if config_ids is None or (isinstance(config_ids, str) and config_ids == "all"):
        selected = list(configs_by_id.values())
    else:
        if isinstance(config_ids, str):
            config_ids = [c.strip() for c in config_ids.split(",") if c.strip()]
        missing = [c for c in config_ids if c not in configs_by_id]
        if missing:
            raise KeyError(f"unknown config ids: {missing}")
        selected = [configs_by_id[c] for c in config_ids]

    if benchmarks is None or (isinstance(benchmarks, str) and benchmarks == "all"):
        bench_list = list(ALL_BENCHMARKS)
    else:
        if isinstance(benchmarks, str):
            benchmarks = [b.strip() for b in benchmarks.split(",") if b.strip()]
        bench_list = list(benchmarks)

    rev = resolve_revision(model_id, revision)
    started = now_iso()
    log(f"[run] model={model_id} revision={rev[:12] if rev else rev} "
        f"configs={[c.id for c in selected]} benchmarks={bench_list} limit={limit}")

    eng = build_engine(engine, model_id, rev, dtype=dtype, max_model_len=max_model_len,
                       gpu_memory_utilization=gpu_memory_utilization)
    tok_probe = probe_tokenization(eng.tokenizer) if eng.tokenizer is not None else {}

    manifest_fields = {
        "git_sha": get_git_sha(),
        "dtype": dtype,
        "max_model_len": max_model_len,
        "engine": engine,
        "gpu_name": _gpu_name(),
        "subsets_seed": seed,
        "pilot": bool(limit is not None or load_manifest(results_dir).get("pilot", False)),
        "prompt_version": __import__("thaievalkit.config", fromlist=["PROMPT_VERSION"]).PROMPT_VERSION,
        "tokenization": {model_id: tok_probe},
        "models": {
            model_id: {
                "revision": rev,
                "dtype": dtype,
                "engine": engine,
                "tokenization": tok_probe,
                "skipped": None,
            }
        },
        "started_at": started,
    }
    manifest_fields.update(_versions())  # keeps None for an absent engine, by design
    update_manifest(results_dir, **manifest_fields)
    if tok_probe.get("multi_token_symbols"):
        log(f"[tokenizer-probe] FINDING multi-token symbols: {tok_probe['multi_token_symbols']}")

    new_rows: list[CellResult] = []
    t0 = time.time()
    n_new_tokens = 0

    for benchmark in bench_list:
        from .loaders import load_benchmark

        subset = load_subset(benchmark, data_dir)
        n_load = subset["n"] if subset else SUBSET_N.get(benchmark)
        items = load_benchmark(benchmark, split="test", n=n_load, seed=seed, labels=labels)
        items = filter_to_subset(items, subset)
        if limit is not None:
            items = items[:limit]
        log(f"[run] {benchmark}: {len(items)} items"
            + (f" (subset n={subset['n']} seed={subset['seed']})" if subset else ""))

        for cfg in selected:
            cfg_hash = config_hash(cfg, labels)
            out_path = raw_path(results_dir, model_id, cfg.id, benchmark)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            done = existing_keys(out_path)

            # Build prompts and cache keys; skip anything already cached.
            pending: list[tuple[Item, str, str, str, str, int]] = []  # item, prompt, key, ph, gold, shots
            shot_cache: dict = {}
            skipped = 0
            for item in items:
                shots = _fewshot_for(item, cfg, shot_cache)
                prepared = prepare(item, cfg)
                prompt = render(item, cfg, shots=shots)
                ph = prompt_hash(prompt)
                key = cache_key(model_id, rev, cfg_hash, ph, cfg.max_new_tokens)
                if key in done:
                    skipped += 1
                    continue
                shots_applied = cfg.shots if shots else 0
                pending.append((item, prompt, key, ph, prepared["answer_index"], shots_applied))

            log(f"[run] {benchmark}/{cfg.id}: cached={skipped} new={len(pending)}")
            if not pending:
                continue

            # Generate in chunks so progress survives crashes.
            chunk = 32
            for start in range(0, len(pending), chunk):
                batch = pending[start:start + chunk]
                gens = eng.generate([b[1] for b in batch], cfg.max_new_tokens)
                with out_path.open("a", encoding="utf-8") as fh:
                    for (item, prompt, key, ph, gold_index, shots_applied), gen in zip(batch, gens):
                        prepared_options = prepare(item, cfg)["options"]
                        res = extract(
                            gen.text,
                            cfg.option_symbols,
                            cfg.extractor,
                            n_options=len(item.options),
                            options=prepared_options,
                        )
                        row = CellResult(
                            key=key,
                            model_id=model_id,
                            config_id=cfg.id,
                            benchmark=benchmark,
                            item_id=item.id,
                            prompt_hash=ph,
                            raw_output=gen.text,
                            parsed_index=res.index,
                            parse_ok=res.parse_ok,
                            method=res.method,
                            gold_index=gold_index,
                            correct=bool(res.parse_ok and res.index == gold_index),
                            n_prompt_tokens=gen.prompt_tokens,
                            n_output_tokens=gen.output_tokens,
                            shots_applied=shots_applied,
                        )
                        fh.write(row.to_json() + "\n")
                        new_rows.append(row)
                        n_new_tokens += gen.output_tokens
                    fh.flush()
                elapsed = max(time.time() - t0, 1e-9)
                log(f"[run] {benchmark}/{cfg.id}: {min(start + chunk, len(pending))}/"
                    f"{len(pending)} new rows, {n_new_tokens / elapsed:.1f} tok/s")

    eng.close()
    assert_unique_keys(results_dir)
    elapsed = time.time() - t0
    rates = {
        "seconds": round(elapsed, 2),
        "new_rows": len(new_rows),
        "new_output_tokens": n_new_tokens,
        "output_tokens_per_s": round(n_new_tokens / elapsed, 2) if elapsed > 0 else None,
    }
    update_manifest(
        results_dir,
        finished_at=now_iso(),
        cells=cell_stats(results_dir),
        last_run=rates,
    )
    log(f"[run] done: {len(new_rows)} new rows in {elapsed:.1f}s "
        f"({rates['output_tokens_per_s']} output tok/s)")
    return {"new_rows": len(new_rows), "elapsed_s": elapsed, "rates": rates}


def measure_determinism(model_id: str, config_id: str, benchmark: str,
                        results_dir: str | Path = "results", data_dir: str | Path = "data",
                        limit: int | None = None, engine: str = "vllm",
                        dtype: str = "bfloat16", max_model_len: int = 4096,
                        gpu_memory_utilization: float = 0.90, revision: str | None = None,
                        seed: int = 0, log=print) -> dict:
    """Re-generate one cell WITHOUT cache and report accuracy difference (§15).

    vLLM temperature 0 is not bitwise deterministic (batching); the expected difference
    is < 0.5 pt. Writes results/determinism.json.
    """
    labels = load_labels()
    cfg = load_configs_by_id()[config_id]
    rev = resolve_revision(model_id, revision)
    eng = build_engine(engine, model_id, rev, dtype=dtype, max_model_len=max_model_len,
                       gpu_memory_utilization=gpu_memory_utilization)
    subset = load_subset(benchmark, data_dir)
    from .loaders import load_benchmark

    n_load = subset["n"] if subset else SUBSET_N.get(benchmark)
    items = filter_to_subset(load_benchmark(benchmark, "test", n_load, seed, labels), subset)
    if limit is not None:
        items = items[:limit]
    shot_cache: dict = {}
    prompts = [render(it, cfg, shots=_fewshot_for(it, cfg, shot_cache)) for it in items]
    golds = [prepare(it, cfg)["answer_index"] for it in items]
    gens = eng.generate(prompts, cfg.max_new_tokens)
    eng.close()
    again = []
    for it, g, gold in zip(items, gens, golds):
        res = extract(g.text, cfg.option_symbols, cfg.extractor,
                      n_options=len(it.options), options=prepare(it, cfg)["options"])
        again.append((it, g, res, gold))

    cached = {r.item_id: r for r in read_cell(raw_path(results_dir, model_id, config_id, benchmark))}
    both = [(it, g, res, gold) for it, g, res, gold in again if it.id in cached]
    acc_cached = sum(cached[it.id].correct for it, *_ in both) / len(both) if both else None
    acc_again = sum((res.index == gold) for _, _, res, gold in both) / len(both) if both else None
    delta = None if acc_cached is None else acc_again - acc_cached
    report = {
        "model_id": model_id,
        "config_id": config_id,
        "benchmark": benchmark,
        "n": len(both),
        "accuracy_cached": acc_cached,
        "accuracy_rerun": acc_again,
        "determinism_delta": delta,
        "timestamp": now_iso(),
    }
    out = Path(results_dir) / "determinism.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    update_manifest(results_dir, determinism=report)
    log(f"[determinism] n={len(both)} cached={acc_cached} rerun={acc_again} delta={delta}")
    return report
