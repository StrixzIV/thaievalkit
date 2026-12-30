# Dataset card (draft) — `thaievalkit/extraction-stress`

Status: **draft — not released.** Depends on the G5 worksheet
(`results/stress_set/worksheet.csv`, produced by `python -m thaievalkit stress`) and on
M's native-speaker verification pass. Nothing here is verified yet.

## What it is

Model outputs from the ThaiEvalKit sweep with a human-verified "correct answer string" per
row, plus whether the harness's extractor proposed the right option. It validates the
extractor before trusting any ThaiMLA numbers (scope memo byproduct 2).

## How the rows are selected (§13)

* stratified: 5 benchmarks × 2 models × 2 configs, sampled with seed 0;
* **plus every row with `parse_ok = False`** in the sweep;
* target size ≈ 300 rows.

## Columns

| column | meaning |
|---|---|
| `item_id` | `{benchmark}:{config}:{row_idx}` — joins to the benchmark item |
| `benchmark` | thai_exam · belebele · xnli · xcopa · wisesight |
| `raw_output` | the model's raw text (unmodified) |
| `gold_option_text` | the option text at the gold index (from `data/raw/*.jsonl`) |
| `proposed_answer_string` | the symbol the extractor proposed (empty if unparsed) |
| `corrected_answer_string` | the human-verified reading of the model's output — an option, a comma-separated list (`A,C`) for a multi-answer, or empty for "no valid option" — never the answer key |
| `verify(y/n)` | **filled by the human verifier** — y = the extractor's reading (symbol, or nothing) matches the human's reading of `raw_output`; n = it does not (then `corrected_answer_string` = what the model actually answered, or blank = no valid option). Blank = unverified |

## Verification protocol

1. M (native Thai speaker) reads `raw_output` and marks `verify(y/n)`; where the proposed
   symbol is wrong, the correct answer string is written in.
2. Rows left blank are reported as **`unverified`** in the dataset card — never
   back-filled, never fabricated.
3. Card metadata records `verified_by: human:native-speaker`, the count verified / total,
   and the `release` git sha of the harness that produced the rows.

## Provenance to record at release

* git sha of the harness at the sweep (G4 manifest `git_sha`), prompt_version,
  model ids + HF revisions (in `results/manifest.json`), dtype bfloat16, decoding
  temperature 0 / top_p 1 / seed 0;
* `LICENSE`: Apache-2.0 for the code and the derived worksheet, with the source
  benchmarks' own licences acknowledged (ThaiExam Apache-2.0, Belebele CC-BY-SA-4.0,
  XNLI CC-BY-NC-4.0, XCOPA CC-BY-4.0, Wisesight — check each HF card before upload).

## Not yet done

* worksheet exists only after G5 (`stress` command);
* verification pass (~6–8 h human, M);
* upload script + dataset repo creation (`thaievalkit/extraction-stress`).
