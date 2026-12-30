# ThaiEvalKit stress-set verification — operator guide

For the §13 native-speaker check of the extraction stress set. Written so a second
person (native Thai speaker, no ML background) can run the same pass.

**What this pass is.** The extractor reads a model's raw output and proposes which option
the model chose (`proposed_answer_string` → `proposed_option_text`). You read the raw
output yourself and say whether the extractor's reading is right. **`verify(y/n)` is about
the extractor, not about whether the model is correct** — the benchmark answer key is
hidden by default so it cannot bias you.

**Scope and time.** ~300 rows; roughly 1–1.5 minutes per row → 5–8 h. Splittable into
sessions (progress is saved per row, resumable) or between two people (see §6).

---

## 0. TL;DR (the whole job in 6 lines)

1. Start the app: `python -m thaievalkit verify --dir results/stress_set`
2. Read the **question + options**, then the **raw output** (the model's own text).
3. Decide which option the model actually answered.
4. Compare with **extractor proposed**:
   * same → press **y**
   * different → press **n**, then click the correct option (or type it, or "none / refusal / unclear")
5. Progress saves on every keypress; close the tab whenever, restart and continue.
6. When done (or at a checkpoint): `python -m thaievalkit verify --dir results/stress_set --apply`

---

## 1. One-time setup

```bash
cd ~/Documents/code_and_scripts/Python/thaievalkit
ls results/stress_set/          # worksheet.csv  worksheet_review.csv  worksheet_meta.json
```

The interpreter on this workstation is the `ml` conda env (the shell injects a foreign
`PYTHONPATH`, so prefix with `env -u PYTHONPATH`):

```bash
env -u PYTHONPATH ~/venv/bin/python -m thaievalkit verify --dir results/stress_set
```

It serves `http://127.0.0.1:8765/` and opens the browser. Options:
`--port 8766` if the port is busy, `--no-open` to skip the browser, `--apply` to merge
(§7). Keep the terminal running while you work; Ctrl-C stops it.

## 2. The screen, top to bottom

```
header   counts: "N / total verified · K marked n · R left" + progress bar
         show: unverified (default) | all | marked n     benchmark: all | thai_exam | …
         [ ] show answer key  (off by default — see §4)
card     [3 / 312] [thai_exam] [Qwen2.5-7B-Instruct · C00] [item id] [verified chip]
         ▸ context (only when the item has a passage — click to open)
         QUESTION (Thai)
         [1] option text        ← "proposed" tag on the option the extractor chose
         [2] option text
         …
         raw output             ← the model's exact text, unmodified (the thing you judge)
                                  [ ⧉ copy raw output ]  ← one click copies the text
         extractor proposed  “ข” → option text     (or "— unparsed —")
         [ ✓ correct (y) ]  [ ✗ wrong (n) ]  [ multi answer (m) ]  [ skip → ]
         (after n:) option buttons, "other answer text" box, [ none / refusal / unclear ]
```

## 3. One row, step by step

1. **Read the question and all options.** Open `context` first when it is present
   (Belebele passage, XNLI/XCOPA premise).
2. **Read the raw output completely.** It can be a bare symbol (`ข.`), a Thai phrase
   (`ข้อ ค`), a short reasoning paragraph ending `คำตอบ: B`, an English sentence, a
   refusal, a wrong symbol (`F`), or empty.
3. **Decide what the model actually answered** — which option (by text or symbol). If the
   model reasons and then commits, the final commitment is its answer.
4. **Compare** that with `extractor proposed`.
5. Press:
   * **y** — the extractor's proposal matches what the model meant. *(auto-advances)*
   * **n** — it does not. The correction panel opens: click the option the model
     actually chose, or type its text + Enter, or press **none / refusal / unclear**.
     *(then auto-advances)*
   * **skip →** — not sure yet; leave it unverified for later.

Everything is saved the instant you press the key ("saved" toast, bottom right).

## 4. Decision rules (with examples)

| situation | raw output (example) | extractor proposed | what to press |
|---|---|---|---|
| bare symbol, right | `ข.` | ข | **y** |
| reasoning + final answer, right | `วิเคราะห์โจทย์แล้ว… \n\nคำตอบ: A` | A | **y** |
| output repeats the option text | `…คือ ตัวเลือกที่เป็นสีแดง` | option text matches | **y** |
| model chose another option | `คำตอบ: ง` | ข | **n**, pick `[4]` |
| phrase mid-sentence caused the pick | `ระหว่างข้อ ก กับข้อ ข ฉันเลือก ข` | something else | **n** + correct option |
| refusal | `ฉันไม่สามารถตอบคำถามนี้ได้` | something / unparsed | **n** → **none / refusal / unclear** |
| no answer / truncated / hedging | `…น่าจะเป็น ก หรือ ข` | any | **n** → **none / refusal / unclear** |
| symbol outside the option set | `F` (options A–E) | — unparsed — | **n** → **none / refusal / unclear** |
| empty output | `` | — unparsed — | **n** → **none / refusal / unclear** |
| **model lists several options** | `A, B, D` · `ข. ข้อ ข และข้อ ค` | — unparsed — / any single | **n** → type `A,B,D` (see below) |
| model hedges between options | `น่าจะเป็น ก หรือ ข` | any | **n** → type `ก,ข` |
| thinking output enumerates all options, then commits | `…ดังนั้นคำตอบคือ ข` | ข | **y** (the final commitment is the answer) |

Rules of thumb:

* **Do not use the answer key to decide y/n.** It is hidden behind the top-right
  checkbox (for reference only, e.g. to check a disputed item). A model can answer a
  different option than the key and the extractor can still read it correctly → that row
  is **y**.
* **Never guess.** Unsure → `skip →` and come back; blanks are reported as `unverified`.
  Do not back-fill or fabricate.
* **Multiple answers are their own category** — easiest via the **`m`** key or the
  `multi answer (m)` / `multi → A,B,D` buttons: they detect the option symbols in the raw
  output and store the comma-separated list automatically. Use the typed box only when
  the list is unusual (mixed scripts, "all of the above" wording, etc.). Some models (notably Qwen2.5-1.5B-Instruct)
  answer with a list of options (`A, B, D`; `ข. ข้อ ข. และข้อ ค.`) instead of one choice,
  mostly in C08 thinking mode. That is the model's behaviour, not an extractor ambiguity:
  * press **n** (an empty or single-symbol reading is not what the model said);
  * in the "other answer text" box type the options the model named, **in its own symbol
    set**, comma-separated, deduplicated, in the order written: `A,B,D` · `ก,ข` ·
    `๑,๒` · `1,3`;
  * do **not** pick one option and do **not** press *none / refusal / unclear* — that button
    is only for outputs naming no valid option (refusal, empty, garbage, or a symbol
    outside the option set);
  * **the answer key plays no role in this row.** Whether the list happens to include the
    key option or misses all of them, the category is the same — a multi-answer. The
    scoring tables count a multi-answer as not a single choice (`correct=false`,
    machine-scored); it is not re-graded by hand.
* **What `corrected_answer_string` means.** It is your verified reading of the model's own
  output — *what the model actually answered* — **not the answer key**. A single-answer
  exam can still get a list from the model (`A, C`): record the list verbatim (`A,C`);
  the key only enters the machine-scored `correct` column, where a list is not a single
  choice → `correct = false`, whether or not the key is inside it.
* A correction is optional when you press n ("none / refusal / unclear" is itself the
  correction: it says the output names no valid option).
* If you press the wrong key: **c** clears the verdict on the current row (or just revisit
  with the `all` filter and press again).

**Option symbols by config** (helps reading `extractor proposed`):
`A B C D E` → C00, C04–C11 · `ก ข ค ง จ` → C01, C12, C13 · `๑ ๒ ๓ ๔ ๕` → C02, C14, C15 ·
`1 2 3 4 5` → C03.

## 5. Keyboard and resuming

| key | action |
|---|---|
| `y` | mark correct |
| `n` | mark wrong (opens correction panel) |
| `m` | **multiple answer**: marks n and fills `corrected_answer_string` with the option symbols detected in the raw output (`A,B,D`, `ก,ข`, `๑,๒`, `1,3`) — one keystroke for the Qwen2.5-1.5B list rows; if no symbol is detected the typed box opens focused |
| ⧉ copy raw output | copies the raw output text (for pasting into another tool) |
| `1`–`5` | in the correction panel: pick that option |
| `Enter` | in the "other answer text" box: save typed correction |
| `←` / `→` | previous / next row in the current filter |
| `c` | clear the verdict of the current row |
| Esc | (click a select/box to leave keyboard mode) |

Progress lives in `results/stress_set/verification.jsonl` (append-only; one JSON line per
keypress, last write per row wins — a row is keyed by `row_key`, not `item_id`, because
one item can occur twice from two models). Restarting the app resumes at the first
unverified row. Don't edit the CSV files by hand.

## 6. Two people / splitting the pass

* **By shift (same workstation, sequential):** hand over the same folder; state persists.
* **By benchmark or by half (parallel):** each person copies the whole
  `results/stress_set/` folder to their own place, verifies only their filter
  (`benchmark = thai_exam` etc.), then send back only their `verification.jsonl`; merge
  by concatenating the two files (`cat a.jsonl b.jsonl > verification.jsonl`), then run
  `--apply` once. Keep the two filters disjoint so no row is judged twice.

## 7. When done — apply

```bash
python -m thaievalkit verify --dir results/stress_set --apply
```

* writes `verify(y/n)` + `corrected_answer_string` into `worksheet.csv` (contract columns
  + the correction column), mirrors `verify(y/n)` into `worksheet_review.csv`;
* updates `worksheet_meta.json` → `verification`: `verified_by: human:native-speaker`
  (only once at least one row is verified), `n_verified`, `n_yes`, `n_no`,
  `n_unverified`, `n_corrected`, `applied_at`;
* blank rows stay blank → reported as `unverified`. Applying twice is idempotent.

Progress against the stage targets (see `docs/verification-milestones.md`):

```bash
python -m thaievalkit verify --dir results/stress_set --status
```

Check the result: header counts in the app, then

```bash
python -c "import json;print(json.load(open('results/stress_set/worksheet_meta.json'))['verification'])"
```

Upload to HF (`thaievalkit/extraction-stress`) is done by the maintainer after the apply.

## 8. Troubleshooting

| symptom | fix |
|---|---|
| `no worksheet in …` | wrong `--dir`; `stress` has not been run yet |
| port already in use | add `--port 8766` |
| page blank / buttons dead | the terminal running the server was closed — restart it |
| a row shows `(empty)` raw output | fine — mark **none / refusal / unclear** |
| I pressed y on a wrong row | `c` clears it; or `show: all`, press n again |
| not sure about a row | `skip →`; it stays in `unverified` for later |

## 9. What this pass does NOT do

* it does not grade the models (that is the `correct` column, machine-computed) and does
  not change the extraction rules;
* it does not touch the sweep's numbers or re-run anything; nothing here invalidates the
  generation cache (`PROMPT_VERSION`, `configs/matrix.yaml`, `configs/labels.yaml` are
  untouched).
