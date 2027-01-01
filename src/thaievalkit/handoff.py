"""Handoff bundle (§14).

    handoffs/thaievalkit/<YYYYMMDD>/
    ├── thai-evalkit-<git-sha>.tar.gz     # repo (no data/) + results/ + REPORT.md + LOGS/
    ├── manifest.json
    ├── summary/  (scores.csv, deltas.csv, extraction_effect.csv, ranking.json,
    │              variance.json, variance_floor.md)
    ├── stress_set/worksheet.csv
    └── SHA256SUMS
"""

from __future__ import annotations

import hashlib
import shutil
import tarfile
from datetime import date
from pathlib import Path

from .analyze import analyze
from .config import find_configs_dir
from .report import build_report
from .runner import get_git_sha, load_manifest


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _repo_root() -> Path:
    return find_configs_dir().parent


def _ignore_repo(root: Path):
    skip_dirs = {".git", "data", "results", "handoffs", "__pycache__", ".pytest_cache",
                 ".venv", "build", "dist", ".mypy_cache", ".ruff_cache", "LOGS"}

    def ignore(dirpath: str, names: list[str]) -> set[str]:
        out = set()
        for n in names:
            if n in skip_dirs or n.endswith(".egg-info") or n.endswith(".pyc"):
                out.add(n)
            if n == ".env" or n.startswith(".env."):
                out.add(n)  # never ship secrets (HF_TOKEN) inside a handoff tarball
        return out

    return ignore


def build_handoff(results_dir: str | Path = "results",
                  out_dir: str | Path | None = None,
                  repo_root: str | Path | None = None,
                  subsets_dir: str | Path = "data/subsets",
                  log=print) -> Path:
    results_dir = Path(results_dir)
    repo_root = Path(repo_root) if repo_root else _repo_root()
    sha = get_git_sha(repo_root)
    day = date.today().strftime("%Y%m%d")
    out_dir = Path(out_dir) if out_dir else repo_root / "handoffs" / "thaievalkit" / day
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. summary tables (regenerated, never hand-edited) + REPORT.md
    summary_dir = results_dir / "summary"
    analyze(results_dir, summary_dir, subsets_dir=subsets_dir, log=log)
    report_path = build_report(results_dir, repo_root / "REPORT.md", subsets_dir=subsets_dir,
                               log=log)

    # 2. record the manifest
    manifest = load_manifest(results_dir)
    if manifest:
        (out_dir / "manifest.json").write_text(
            __import__("json").dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    # 3. copy summary/ and stress_set/
    for sub in ("summary", "stress_set"):
        src = results_dir / sub
        dst = out_dir / sub
        if src.exists():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)

    # 4. tarball: repo (no data/) + results/ + REPORT.md + LOGS/
    staging = out_dir / "_staging" / "thai-evalkit"
    if staging.parent.exists():
        shutil.rmtree(staging.parent)
    shutil.copytree(repo_root, staging, ignore=_ignore_repo(repo_root))
    if results_dir.exists():
        shutil.copytree(results_dir, staging / "results",
                        ignore=shutil.ignore_patterns("_staging"))
    shutil.copy2(report_path, staging / "REPORT.md") if report_path.exists() else None
    logs = staging / "LOGS"
    logs.mkdir(exist_ok=True)
    src_logs = repo_root / "LOGS"
    if src_logs.is_dir():
        for p in sorted(src_logs.iterdir()):
            if p.is_file():
                shutil.copy2(p, logs / p.name)
    (logs / "README.txt").write_text(
        f"handoff built from results={results_dir}\n", encoding="utf-8")

    tarball = out_dir / f"thai-evalkit-{sha}.tar.gz"
    with tarfile.open(tarball, "w:gz") as tf:
        tf.add(staging, arcname="thai-evalkit")
    shutil.rmtree(staging.parent)

    # 5. SHA256SUMS over every artifact except the sums file itself
    artifacts = sorted(
        p for p in out_dir.rglob("*")
        if p.is_file() and p.name != "SHA256SUMS" and "_staging" not in p.parts
    )
    sums = out_dir / "SHA256SUMS"
    sums.write_text(
        "\n".join(f"{sha256_file(p)}  {p.relative_to(out_dir)}" for p in artifacts) + "\n",
        encoding="utf-8",
    )
    log(f"[handoff] {out_dir} · tarball={tarball.name} · files={len(artifacts)} · sha={sha[:12]}")
    return out_dir
