#!/usr/bin/env python3
"""Rebuild the HF dataset card `README.md` and upload it to the Hub.

The canonical source of the card is `docs/dataset-card-extraction-stress.md`
(git-tracked). This script prepends the Hugging Face YAML front matter, writes
`handoffs/thaievalkit/20270101/hf_upload/README.md` and uploads that one file.

    python scripts/publish_dataset_card.py --dry-run   # rebuild the local README only
    python scripts/publish_dataset_card.py             # rebuild + upload to the Hub

Token: read from `./.env` (HF_TOKEN=...), never printed. Repo/upload settings can be
overridden with --repo / --hf-dir.
"""

from __future__ import annotations

import argparse
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CARD = REPO_ROOT / "docs" / "dataset-card-extraction-stress.md"
HF_DIR = REPO_ROOT / "handoffs" / "thaievalkit" / "20270101" / "hf_upload"
README = HF_DIR / "README.md"
DEFAULT_REPO = "thaievalkit/thaievalkit-extraction-stress"

FRONT_MATTER = """---
license: other
license_name: apache-2.0-derived
license_link: LICENSE
language:
- th
pretty_name: ThaiEvalKit extraction stress set
size_categories:
- 1K<n<10K
task_categories:
- question-answering
- text-classification
tags:
- thai
- evaluation
- answer-extraction
configs:
- config_name: default
  data_files:
  - split: train
    path: worksheet.csv
---

# ThaiEvalKit extraction stress set

"""


def build_readme(card_path: Path = CARD, out_path: Path = README) -> Path:
    card = card_path.read_text(encoding="utf-8")
    body = card.split("\n", 1)[1].lstrip() if card.startswith("# ") else card.lstrip()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(FRONT_MATTER + body, encoding="utf-8")
    return out_path


def read_token(env_path: Path = REPO_ROOT / ".env") -> str:
    line = env_path.read_text(encoding="utf-8").strip()
    for raw in line.splitlines():
        raw = raw.strip()
        if raw.startswith("export "):
            raw = raw[len("export "):]
        if raw.startswith("HF_TOKEN="):
            return raw.split("=", 1)[1].strip().strip('"').strip("'")
    return line.strip().strip('"').strip("'")


def upload(readme_path: Path, repo: str, message: str, token: str) -> str:
    from huggingface_hub import HfApi

    api = HfApi(token=token)
    c = api.upload_file(path_or_fileobj=str(readme_path), path_in_repo="README.md",
                        repo_id=repo, repo_type="dataset", commit_message=message)
    return getattr(c, "commit_url", "") or str(c)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--hf-dir", default=str(HF_DIR))
    ap.add_argument("--message", default="Update dataset card")
    ap.add_argument("--dry-run", action="store_true", help="rebuild README.md, do not upload")
    args = ap.parse_args()

    readme = build_readme(out_path=Path(args.hf_dir) / "README.md")
    print(f"[card] wrote {readme}")
    if args.dry_run:
        return 0
    token = read_token()
    if not token:
        print("[card] no HF_TOKEN in ./.env — cannot upload")
        return 2
    print("[card] uploaded:", upload(readme, args.repo, args.message, token))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
