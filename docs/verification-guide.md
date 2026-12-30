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
3. Ask: **is the extractor's reading right?** Its reading is **extractor proposed** — a
   symbol, or "— unparsed —" (it read nothing).
   * right → press **y** (also right when it correctly reads nothing: refusal, empty, list, out-of-set symbol)
   * wrong → press **n**, then say what the model actually answered (option / list / type it /
     "no valid answer")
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
         show: unverified (default) | all | marked y | marked n   benchmark: all | thai_exam | …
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

## 4. What y/n means — the one rule

**`verify(y/n)` = does the extractor's reading agree with yours?**

The extractor's reading is on screen as `extractor proposed`: a symbol (`ข` → option text)
or **— unparsed —** (it read nothing).

```
y  the extractor's reading is right — including "— unparsed —" when the text really
   contains no single valid answer (refusal, empty, list, hedge, out-of-set symbol)

n  the extractor's reading is wrong — you say what the model actually answered:
     click the option the model chose                  → corrected "ข" (its symbol)
     the model named several options (list)            → corrected "A,B,D"  (m key)
     the text names no valid option at all             → press "no valid answer"
```

A blank `corrected_answer_string` on an **n** row therefore means "the text names no valid
option". `verify` measures the **extractor**, never the model, and never the answer key.

| situation | raw output (example) | extractor proposed | what to press |
|---|---|---|---|
| bare symbol, right | `ข.` | ข | **y** |
| reasoning + final answer, right | `วิเคราะห์โจทย์แล้ว… \n\nคำตอบ: A` | A | **y** |
| output repeats the option text | `…คือ ตัวเลือกที่เป็นสีแดง` | option text matches | **y** |
| model chose another option | `คำตอบ: ง` | ข | **n**, pick `[4]` |
| phrase mid-sentence caused the pick | `ระหว่างข้อ ก กับข้อ ข ฉันเลือก ข` | something else | **n** + correct option |
| model multi-selects several options | `A, B, D` | — unparsed — or one of them | **n** → `A,B,D` (or **m**) |
| symbol and text conflict / hallucinated answer | `ข. ข้อ ข. และข้อ ค.` (symbol = [2], text = [5]) | — unparsed — | **n** → **no valid answer** (unclear) |
| truncated enumeration, no commitment | `1. …\n2. …\n3` | — unparsed — | **n** → **no valid answer** (unclear, not **m**) |
| model answered one option, extractor missed it | `คำตอบ: ข` | — unparsed — | **n** → pick the option |
| text is a refusal / hedge, extractor proposed a symbol | `ฉันไม่สามารถตอบคำถามนี้ได้` | A | **n** → **no valid answer** |
| refusal / empty / garbage / symbol outside the set, extractor left it unparsed | `F` · `` · `ฉันไม่สามารถ…` | — unparsed — | **y** (it correctly read nothing) |
| thinking output enumerates all options, then commits | `…ดังนั้นคำตอบคือ ข` | ข | **y** (final commitment is the answer) |

Rules of thumb:

* **The answer key never enters y/n.** It is hidden behind the top-right checkbox (for
  reference only, e.g. to check a disputed item). A model can answer a different option
  than the key and the extractor can still read it correctly → that row is **y**.
* **Never guess.** Unsure → `skip →` and come back; blanks are reported as `unverified`.
  Do not back-fill or fabricate.
* **Multiple answers** — the model names several options (`A, B, D`; `ข. ข้อ ข. และข้อ ค.`,
  mostly Qwen2.5-1.5B-Instruct in C08 thinking mode). That is the model's behaviour, not
  an extractor ambiguity; it is its own category:
  * press **n** (an empty or single-symbol reading is not what the model said);
  * the **m** key (or the `multi answer (m)` / `multi → A,B,D` buttons) records the
    detected options (symbols, or option texts that appear in the output) as a
    comma-separated list in the config's own symbol set:
    `A,B,D` · `ก,ข` · `๑,๒` · `1,3`; use the typed box for unusual lists;
  * do **not** pick one option, and do **not** press *no valid answer* — that button is for
    text naming no valid option at all;
  * the answer key plays no role: a list is not a single choice → the machine-scored
    `correct` column is `false`, whether or not the key is inside it.
* **`m` is for multi-selection behaviour only** — the model deliberately answers with a
  set of options (`A, B, D`; `ข. ข้อ ข. และข้อ ค.` meaning "statements B and C").
* **Conflicting or nonsensical output → `n` → no valid answer.** If the symbol and the
  text contradict each other (e.g. `ข. ข้อ ข. และข้อ ค.` where the leading `ข.` is option
  [2]'s symbol but the text is option [5]'s), or the text is hallucinated and maps to no
  coherent choice, it is a bad answer, not a multi-selection: press **n** →
  **no valid answer (refusal / none / unclear)** (blank `corrected_answer_string`).
  Do not use `m` for these.
* **What `corrected_answer_string` means.** Your verified reading of the model's output —
  *what the model actually answered* — **not the answer key**. A single-answer exam can
  still get a list (`A,C`): record it verbatim.
* A correction is optional when you press n; pressing **no valid answer** is itself the
  correction (it records the reading "no valid option in the text").
* If you press the wrong key: **c** clears the verdict on the current row (or revisit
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
| restore (in **decision history**) | put back an earlier verdict of this row (see §5) |
| Esc | (click a select/box to leave keyboard mode) |

**Going back / fixing a mistake.** `show: marked y` or `marked n` lists everything you have
decided; open any row, expand **decision history (N)** to see every earlier verdict with
its timestamp and press **restore** to put that one back (it appends a new record — the
history is never erased). `c` clears the current row back to unverified. `all` shows every
row with its verdict chip; `←`/`→` walks the list.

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
