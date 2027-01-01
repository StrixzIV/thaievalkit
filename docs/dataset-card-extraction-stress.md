# Dataset card — StrixzIV/thaievalkit-extraction-stress

Status: **released** — Released at https://huggingface.co/datasets/StrixzIV/thaievalkit-extraction-stress (commit `2e95714e27a3`, 2027-01-01; the `thaievalkit` namespace is not an org yet — the repo lives under StrixzIV and can be transferred when the org exists). Note: empty strings load as `null` in the Hub viewer. Built by
`python -m thaievalkit stress`; verified by M (native Thai speaker) through the local
verifier (`thaievalkit verify`), 2026-12-30 → 2027-01-01; applied 2027-01-01T15:55:54Z.
Source rows: the G4 sweep (`results/raw/**`, git sha `4932cd75…`, prompt_version
`v1`).

## What it is

Model outputs from the ThaiEvalKit sweep with a human-verified reading of "what the model
actually answered" per row, plus whether the harness's extractor proposed the right
option. It validates the extractor before trusting any ThaiMLA numbers (scope memo
byproduct 2).

## Row selection (§13)

* **every `parse_ok = False` row** of the sweep — 9,330 rows;
* plus the stratified sample (5 benchmarks × 2 models × 2 configs, seed 0) of parsed
  rows — 20 rows;
* total **9,350 rows** = **5,635 unique `row_key`s** (`item_id + raw_output`; identical
  outputs across models/configs share a key and one verdict covers all their rows).

## Columns

| column | meaning |
|---|---|
| `item_id` | `{benchmark}:{config}:{row_idx}` — joins to the benchmark item |
| `benchmark` | thai_exam · belebele · xnli · xcopa · wisesight |
| `raw_output` | the model's raw text (unmodified) |
| `gold_option_text` | the option text at the gold index (from `data/raw/*.jsonl`) |
| `proposed_answer_string` | the symbol the extractor proposed (empty if unparsed) |
| `corrected_answer_string` | the human-verified reading of the model's output — one option symbol (`ข`), a comma-separated list for a multi-answer (`A,B,D`), or empty = the text names no valid option. **Never the answer key.** |
| `verify(y/n)` | the human's verdict on the extractor's reading: `y` = the proposed symbol is the right reading; `n` = it is not (read together with `corrected_answer_string`) |

### How to read `verify(y/n)`

* **`y`** — the extractor's proposal is the correct reading of `raw_output` (20 of the
  20 parsed anchors; plus 1 unparsed row whose key is shared with an anchor).
* **`n`** — the extractor did not produce a valid reading. All 9,330 parse-failure rows
  are `n`; the human reading is in `corrected_answer_string`:
  * non-empty single symbol → the model named one option (extractor missed it);
  * comma-separated list → the model named several options (multi-answer);
  * blank → the text names **no valid option** (refusal, empty, hedge, truncated
    enumeration, symbol off the option set, conflicting/hallucinated answer).

## Verified counts (applied, 2027-01-01)

| block | rows | verify y | verify n | single | multi | blank |
|---|---|---|---|---|---|---|
| parsed anchors | 20 | 20 | 0 | 0 | 0 | 0 |
| unparsed census | 9,330 | 1 | 9,329 | 7,469 | 589 | 1,271 |

* **strict-parser misses**: 8,058 / 9,330 unparsed rows (**86.4 %**) name a valid option
  the strict extractor did not parse — single 7,469 · multi 589; 1,271 rows (13.6 %)
  name no valid option.
* extractor reading right on the parsed anchors: **20 / 20**.
* one unparsed row (typhoon2-8B C03, raw `D`) reads `y`: its `row_key` is shared with the
  Qwen2.5-7B C00 anchor (raw `D`, where `D` is option [4]'s symbol) — verdicts are per
  `row_key`, so the anchor's y covers the identical raw text in C03.
* `verified_by: human:native-speaker` · `n_verified: 9,350` · `n_unverified: 0` ·
  `n_yes: 21` · `n_no: 9,329` · `n_corrected: 8,058`.
  (see `results/stress_set/worksheet_meta.json` → `verification`)

## Verification protocol

1. M (native Thai speaker) read each row's `raw_output` against the options and the
   extractor's proposal in the local web verifier (answer key hidden by default);
   single key presses: `y` = reading right, `n` = wrong → record the model's actual
   answer (option click → its symbol · `m` → multi list · typed box) or
   "no valid answer / refusal / unclear" (blank).
2. Every verdict is append-only in `results/stress_set/verification.jsonl` keyed by
   `row_key` (5,635 records after `--compact`); `verify --apply` writes the two columns
   into `worksheet.csv` and the counts into `worksheet_meta.json`.
3. Rows left blank are reported as **`unverified`** — never back-filled, never
   fabricated (none left).

## Provenance

* harness git sha at the sweep: `4932cd75…` (G4 manifest `git_sha`), prompt_version,
  model ids + HF revisions (in `results/manifest.json`), dtype bfloat16, decoding
  temperature 0 / top_p 1 / seed 0;
* `LICENSE`: Apache-2.0 for the code and the derived worksheet, with the source
  benchmarks' own licences acknowledged (ThaiExam Apache-2.0, Belebele CC-BY-SA-4.0,
  XNLI CC-BY-NC-4.0, XCOPA CC-BY-4.0, Wisesight — check each HF card before upload).

## Still to do at release

* create the HF dataset repo StrixzIV/thaievalkit-extraction-stress and upload
  `worksheet.csv` (+ this card + LICENSE) — needs the HF token / org access;
* add `release` git sha of the harness that produced the final worksheet.
