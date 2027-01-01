# ThaiEvalKit

A Thai evaluation harness that treats **Thai-script answer conventions** — option symbols
(`ก/ข/ค/ง` vs `A/B/C/D`), numeral script (`๑๒๓` vs `123`), answer-extraction strictness,
and Thai thinking mode — as configurable evaluation variables.

`IMPLEMENTATIONS.md` is the contract for v0.1 (the research scope is the companion
`scope-thaievalkit-harness-and-thai-orthography-audit.md`).

**v0.1 scope:** inference only. No training, no fine-tuning, no logits scoring
(reserved for v0.2), no LLM-as-judge.

## Install

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"            # harness (loaders, extract, analyze)
pip install -e ".[dev,infer]"      # + transformers fallback (smoke tests)
pip install -e ".[dev,vllm]"       # + vLLM engine (full sweep, CUDA box)
```

Python ≥ 3.10. `configs/` at the repo root is discovered automatically
(override with `THAIEVALKIT_CONFIGS=/path/to/configs`).

## Quick start

```bash
python -m thaievalkit fetch   --out data/raw          # G1: schemas + counts
python -m thaievalkit subsets --seed 0 --n 300 --out data/subsets
python -m thaievalkit configs                          # 16 configs + hashes
python -m thaievalkit run --model Qwen/Qwen2.5-1.5B-Instruct \
    --configs all --benchmarks thai_exam --limit 50   # G2 pilot
python -m thaievalkit analyze --results results/ --out results/summary/
python -m thaievalkit report  --results results/ --out REPORT.md
python -m thaievalkit stress  --results results/ --out results/stress_set/
python -m thaievalkit verify  --dir results/stress_set --apply   # after the human pass
python -m thaievalkit rescore --results results/                 # v0.2: verified readings → verified_*
python -m thaievalkit handoff --out handoffs/thaievalkit/YYYYMMDD/
```

## What each piece does

* `configs/matrix.yaml` — the 16-config factor matrix (C00 reference, OFAT over
  O/N/E/T, reference factors, 2³ corners). `configs/labels.yaml` — frozen Thai
  class-label strings (in the config hash). `configs/models.yaml` — pinned HF ids.
* `loaders/` — ThaiExam (565 usable test items across `onet`, `a_level`, `ic`, `tgat`,
  `tpat1` + 5-shot `train`), Belebele `tha_Thai` (900 → sample 300), XNLI-th (5,010 →
  300), XCOPA-th (500), Wisesight (2,671 → 300). Deterministic subsets via
  `random.Random(0).sample(indices, n)` sorted; ids recorded in `data/subsets/`.
* `prompts.py` — `render(item, cfg, shots=None)`; `{instruction}\n\n{shots}{context}{question}\n\n{options}\n\n{answer_format}`.
  The N numeral factor applies to question/context/option text only; symbols are the O factor.
* `extract.py` — `extract(raw, symbol_set, level)`; levels `strict` (symbol_exact),
  `thai_aware` (+ thai_phrase), `lenient` (+ option_text, last match wins).
  Confidence-safe: two distinct symbols → unparseable.
  Note: `strict` literally accepts a symbol at the start of a line or as the final
  standalone token (per §8), so `"คำตอบ: ข"` parses under `strict` too — the
  `symbol_exact` method name records that.
* `runner.py` — vLLM engine (bf16, temperature 0, seed 0, n=1) + transformers fallback
  (single-item smoke tests). Every generation is cached to
  `results/raw/{model_slug}/{config_id}/{benchmark}.jsonl` keyed by
  `sha256(model_id + revision + config_hash + prompt_hash + sampling_json)`; re-runs are
  no-ops (duplicate keys are asserted away). `results/manifest.json` records git sha,
  model revisions, dtype, versions, GPU, subset seed, timestamps, per-cell counts,
  and the tokenizer probe (single-token check for `ก`…`จ`, `๑`…`๕`, `A`…`E`).
* `analyze.py` — `scores.csv`, `deltas.csv` (primary configs), `reference_effects.csv`,
  `extraction_effect.csv`, `ranking.json` (Kendall τ + rank ranges), `variance.json`
  (partial η²), `variance_floor.md`.
* `report.py` — `REPORT.md` + `PROTOCOL.md` (generated verbatim from the §7 template).
* `stress.py` — §13 extraction stress-set worksheet (stratified + every unparsed row).
* `rescore.py` — v0.2: folds the human-verified readings back into scoring —
  `verified_scores.csv`, `verified_effect.csv`, `error_taxonomy.csv`, and the §10 stack
  re-run on the verified reading (`verified_deltas/ranking/variance/floor`). Strict
  accuracy is regression-guarded against `scores.csv`.
* `handoff.py` — §14 tarball + summary + manifest + worksheet + SHA256SUMS (skips `.env`).

## Gates

* **G0** `pytest tests` green (extraction covers 3 levels × 4 symbol sets).
* **G1** `fetch` prints schemas and counts: ThaiExam 565, Belebele 900, XNLI 5,010,
  XCOPA 500, Wisesight ≥ 300.
* **G2** 50-item pilot, 2 models × C00/C01 on `thai_exam` — accuracy, parse_ok rate,
  tokens/s, projected GPU-hours. **Stop and report here before any full sweep.**

## Notes on the cache

`PROMPT_VERSION`, `configs/matrix.yaml`, and `configs/labels.yaml` all enter the
config hash. Editing any of them invalidates the cache by design — not a bug.

## Verifying the extraction stress set (§13)

After `stress` writes `results/stress_set/worksheet.csv` (contract columns) and
`worksheet_review.csv` (same rows + item text, model/config, resolved proposal):

```bash
python -m thaievalkit verify --dir results/stress_set      # local webapp on http://127.0.0.1:8765
python -m thaievalkit verify --dir results/stress_set --apply   # merge verdicts back into worksheet.csv
python -m thaievalkit verify --dir results/stress_set --status  # progress vs the milestones (docs/verification-milestones.md)
```

* keys: `y` correct · `n` wrong · `←/→` move · `1–5` pick the correct option when marking `n`;
  filter by unverified / all / marked-n and by benchmark.
* verdicts are appended to `verification.jsonl` keyed by a per-row `row_key`
  (`sha1(item_id + raw_output)`) — one item can appear twice from two models, so `item_id`
  alone is not unique.
* `--apply` writes the `verify(y/n)` column (plus `corrected_answer_string`) into
  `worksheet.csv` and sets `verified_by` + counts in `worksheet_meta.json`; blank rows stay
  blank and are reported as `unverified`.

## Sharing with the maintainer (repo mirror on mirror-host)

The repo is mirrored as a bare git repository on the the maintainer box, so she can sync
directly instead of receiving tarballs:

```
origin (workstation)  →  user@ssh.example.invalid:workspace/repos/thaievalkit.git   (bare, branch main)
                          working clone for the maintainer: ~/workspace/repos/thaievalkit
```

From the workstation (the maintainer / M):

```bash
git push mirror main            # push after every commit
```

From the the maintainer box:

```bash
cd ~/workspace/repos/thaievalkit && git pull --ff-only
```

Handoff bundles (`handoffs/thaievalkit/<date>/`) still carry the frozen evidence
(summary tables, manifest, SHA256SUMS) — the mirror carries the code.

