"""Command line interface (§11).

    python -m thaievalkit fetch  --out data/raw
    python -m thaievalkit subsets --seed 0 --n 300 --out data/subsets
    python -m thaievalkit configs
    python -m thaievalkit run --model <hf_id> --configs all --benchmarks all --limit 50
    python -m thaievalkit analyze --results results/ --out results/summary/
    python -m thaievalkit report  --results results/ --out docs/REPORT.md
    python -m thaievalkit stress  --results results/ --out results/stress_set/
    python -m thaievalkit determinism --model <hf_id> --config C00 --benchmark thai_exam
    python -m thaievalkit handoff --out handoffs/thaievalkit/YYYYMMDD/
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import BENCHMARKS, expand_matrix, load_labels, load_matrix


def _print(msg: str = "") -> None:
    print(msg, flush=True)


# --- fetch -----------------------------------------------------------------------------------


def cmd_fetch(args) -> int:
    from .loaders import EXPECTED_COUNTS, get_loader

    labels = load_labels()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    benches = list(BENCHMARKS) if args.benchmarks == "all" else [
        b.strip() for b in args.benchmarks.split(",") if b.strip()
    ]

    schema_report: dict = {}
    problems: list[str] = []
    for bench in benches:
        mod = get_loader(bench)
        rep = mod.report(split="test")
        items = mod.load(split="test", n=None, seed=0, labels=labels)
        snapshot = out / f"{bench}.jsonl"
        with snapshot.open("w", encoding="utf-8") as fh:
            for it in items:
                fh.write(it.to_json() + "\n")
        rep["usable_items"] = len(items)
        rep["snapshot"] = str(snapshot)
        expected = EXPECTED_COUNTS.get(bench)
        if expected is not None and len(items) != expected:
            problems.append(f"{bench}: got {len(items)} usable items, expected {expected}")
        if bench == "wisesight" and len(items) < 300:
            problems.append(f"wisesight: got {len(items)} usable items, expected >= 300")
        schema_report[bench] = rep
        _print(f"[fetch] {bench}: {len(items)} usable items -> {snapshot}")

    (out / "schema_report.json").write_text(
        json.dumps(schema_report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _print("")
    _print("[fetch] G1 count check:")
    for bench, rep in schema_report.items():
        _print(f"  {bench:10s} usable={rep['usable_items']} "
               f"expected={EXPECTED_COUNTS.get(bench)}")
    if problems:
        _print("[fetch] FAILED count check:")
        for p in problems:
            _print(f"  - {p}")
        return 1
    _print("[fetch] G1 counts OK")
    return 0


# --- subsets ---------------------------------------------------------------------------------


def cmd_subsets(args) -> int:
    from .loaders import load_benchmark
    from .runner import write_subset

    labels = load_labels()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # ThaiExam is used in full (565); XCOPA full (500); the other three sampled to n.
    # Wisesight's HF test split is 2,671 rows → sample n; Belebele 900 → n; XNLI 5,010 → n.
    sampled = {"belebele": args.n, "xnli": args.n, "wisesight": args.n}

    manifest = {}
    for bench in BENCHMARKS:
        n = sampled.get(bench)
        items = load_benchmark(bench, split="test", n=n, seed=args.seed, labels=labels)
        ids = [it.id for it in items]
        p = write_subset(bench, ids, args.seed, out)
        manifest[bench] = {"n": len(ids), "seed": args.seed, "file": str(p)}
        _print(f"[subsets] {bench}: n={len(ids)} seed={args.seed} -> {p}")
    (out / "subsets_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


# --- configs ---------------------------------------------------------------------------------


def cmd_configs(args) -> int:
    from .config import find_configs_dir

    matrix = load_matrix()
    expanded = expand_matrix(matrix)
    out = Path(args.out) if args.out else find_configs_dir() / "matrix.expanded.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(expanded, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _print(f"[configs] {len(expanded)} configs -> {out}")
    for c in expanded:
        _print(f"  {c['id']}  {c['config_hash'][:12]}  {c['role']:12s} "
               f"O={c['option_symbols']} N={c['numeral_script']} E={c['extractor']} "
               f"T={c['thinking']} instr={c['instruction']} shots={c['shots']} "
               f"order={c['order']} max_new_tokens={c['max_new_tokens']}")
    return 0


# --- run -------------------------------------------------------------------------------------


def cmd_run(args) -> int:
    from .runner import run

    try:
        run(
            model_id=args.model,
            config_ids=args.configs,
            benchmarks=args.benchmarks,
            results_dir=args.results,
            data_dir=args.data,
            limit=args.limit,
            engine=args.engine,
            dtype=args.dtype,
            max_model_len=args.max_model_len,
            gpu_memory_utilization=args.gpu_memory_utilization,
            revision=args.revision,
            seed=args.seed,
            log=_print,
        )
    except PermissionError as exc:
        _print(str(exc))
        _print(f"[run] SKIPPED: license ({args.model})")
        return 2
    return 0


# --- analyze / report ------------------------------------------------------------------------


def cmd_analyze(args) -> int:
    from .analyze import analyze

    analyze(results_dir=args.results, out_dir=args.out, subsets_dir=args.subsets,
            strict=args.strict, log=_print)
    return 0


def cmd_rescore(args) -> int:
    from .rescore import rescore

    rescore(results_dir=args.results, worksheet=args.worksheet, out_dir=args.out,
            subsets_dir=args.subsets, log=_print)
    return 0


def cmd_report(args) -> int:
    from .report import build_report

    build_report(results_dir=args.results, out_path=args.out, subsets_dir=args.subsets,
                 strict=args.strict, log=_print)
    return 0


def cmd_stress(args) -> int:
    from .stress import build_stress_set

    path = build_stress_set(results_dir=args.results, out_dir=args.out, data_dir=args.data,
                            n_target=args.n, seed=args.seed)
    _print(f"[stress] worksheet -> {path}")
    return 0


def cmd_determinism(args) -> int:
    from .runner import measure_determinism

    try:
        measure_determinism(
            model_id=args.model, config_id=args.config, benchmark=args.benchmark,
            results_dir=args.results, data_dir=args.data, limit=args.limit,
            engine=args.engine, dtype=args.dtype, max_model_len=args.max_model_len,
            gpu_memory_utilization=args.gpu_memory_utilization, revision=args.revision,
            log=_print,
        )
    except PermissionError as exc:
        _print(str(exc))
        return 2
    return 0


def cmd_verify(args) -> int:
    from .verify import (apply_verification, compact_state, milestone_report,
                         render_milestone_report, serve)

    if args.compact:
        res = compact_state(args.dir)
        _print(f"[verify] compacted verification.jsonl: {res['before']} -> {res['after']} records (last write per row kept)")
        return 0
    if args.status:
        rep = milestone_report(args.dir, data_dir=args.data)
        if args.json:
            _print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            _print(render_milestone_report(rep))
        return 0
    if args.apply:
        res = apply_verification(args.dir)
        _print(f"[verify] applied: {json.dumps(res['progress'], ensure_ascii=False)} -> {res['worksheet']}")
        return 0
    serve(args.dir, data_dir=args.data, host=args.host, port=args.port,
          open_browser=not args.no_open, log=_print)
    return 0


def cmd_handoff(args) -> int:
    from .handoff import build_handoff

    out = build_handoff(results_dir=args.results, out_dir=args.out,
                        repo_root=args.repo_root, subsets_dir=args.subsets, log=_print)
    _print(f"[handoff] {out}")
    return 0


# --- parser ----------------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="thaievalkit", description="Thai evaluation harness (ThaiEvalKit)")
    sub = p.add_subparsers(dest="command", required=True)

    f = sub.add_parser("fetch", help="fetch the 5 benchmarks and print schemas/counts")
    f.add_argument("--out", default="data/raw")
    f.add_argument("--benchmarks", default="all")
    f.set_defaults(func=cmd_fetch)

    s = sub.add_parser("subsets", help="write deterministic per-benchmark subsets")
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--n", type=int, default=300)
    s.add_argument("--out", default="data/subsets")
    s.set_defaults(func=cmd_subsets)

    c = sub.add_parser("configs", help="write matrix.expanded.json + hashes")
    c.add_argument("--out", default=None,
                   help="output path (default: matrix.expanded.json next to the configs)")
    c.set_defaults(func=cmd_configs)

    r = sub.add_parser("run", help="run model × config × benchmark cells (cached)")
    r.add_argument("--model", required=True)
    r.add_argument("--configs", default="all", help="'all' or comma-separated config ids")
    r.add_argument("--benchmarks", default="all", help="'all' or comma-separated benchmarks")
    r.add_argument("--limit", type=int, default=None, help="pilot only: first N items per cell")
    r.add_argument("--results", default="results")
    r.add_argument("--data", default="data")
    r.add_argument("--engine", default="vllm", choices=["vllm", "transformers"])
    r.add_argument("--dtype", default="bfloat16")
    r.add_argument("--max-model-len", type=int, default=4096)
    r.add_argument("--gpu-memory-utilization", type=float, default=0.90)
    r.add_argument("--revision", default=None)
    r.add_argument("--seed", type=int, default=0)
    r.set_defaults(func=cmd_run)

    a = sub.add_parser("analyze", help="write results/summary/* from results/raw")
    a.add_argument("--results", default="results")
    a.add_argument("--out", default=None, help="default: results/summary")
    a.add_argument("--subsets", default="data/subsets")
    a.add_argument("--strict", action="store_true",
                   help="force the n == subset size assertion even if manifest has pilot=true")
    a.set_defaults(func=cmd_analyze)

    rs = sub.add_parser("rescore", help="v0.2: fold the verified stress-set readings into scoring")
    rs.add_argument("--results", default="results")
    rs.add_argument("--worksheet", default=None,
                    help="verified worksheet.csv (default: results/stress_set/worksheet.csv)")
    rs.add_argument("--out", default=None, help="output dir (default: results/summary)")
    rs.add_argument("--subsets", default="data/subsets")
    rs.set_defaults(func=cmd_rescore)

    rp = sub.add_parser("report", help="regenerate summary + REPORT.md + PROTOCOL.md")
    rp.add_argument("--results", default="results")
    rp.add_argument("--out", default="docs/REPORT.md")
    rp.add_argument("--subsets", default="data/subsets")
    rp.add_argument("--strict", action="store_true")
    rp.set_defaults(func=cmd_report)

    st = sub.add_parser("stress", help="build the extraction stress-set worksheet (§13)")
    st.add_argument("--results", default="results")
    st.add_argument("--out", default=None)
    st.add_argument("--data", default="data")
    st.add_argument("--n", type=int, default=300)
    st.add_argument("--seed", type=int, default=0)
    st.set_defaults(func=cmd_stress)

    d = sub.add_parser("determinism", help="re-run one cell and report determinism_delta")
    d.add_argument("--model", required=True)
    d.add_argument("--config", default="C00")
    d.add_argument("--benchmark", default="thai_exam")
    d.add_argument("--limit", type=int, default=None)
    d.add_argument("--results", default="results")
    d.add_argument("--data", default="data")
    d.add_argument("--engine", default="vllm", choices=["vllm", "transformers"])
    d.add_argument("--dtype", default="bfloat16")
    d.add_argument("--max-model-len", type=int, default=4096)
    d.add_argument("--gpu-memory-utilization", type=float, default=0.90)
    d.add_argument("--revision", default=None)
    d.set_defaults(func=cmd_determinism)

    vv = sub.add_parser("verify", help="local webapp for the §13 stress-set verification pass")
    vv.add_argument("--dir", default="results/stress_set")
    vv.add_argument("--data", default="data")
    vv.add_argument("--host", default="127.0.0.1")
    vv.add_argument("--port", type=int, default=8765)
    vv.add_argument("--no-open", action="store_true")
    vv.add_argument("--apply", action="store_true",
                    help="merge verification.jsonl into worksheet.csv + worksheet_meta.json")
    vv.add_argument("--status", action="store_true",
                    help="print progress against the verification milestones")
    vv.add_argument("--compact", action="store_true",
                    help="rewrite verification.jsonl with one (last) record per row key")
    vv.add_argument("--json", action="store_true", help="with --status: machine-readable")
    vv.set_defaults(func=cmd_verify)

    h = sub.add_parser("handoff", help="build the handoff bundle (§14)")
    h.add_argument("--results", default="results")
    h.add_argument("--out", default=None)
    h.add_argument("--repo-root", default=None)
    h.add_argument("--subsets", default="data/subsets")
    h.set_defaults(func=cmd_handoff)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
