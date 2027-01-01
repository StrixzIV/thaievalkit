# ThaiEvalKit PROTOCOL.md

Generated from `src/thaievalkit/prompts.py` — `PROMPT_VERSION = 0.1.0`.

## Prompt template

```
{instruction}\n\n{context_block}{question}\n\n{options_block}\n\n{answer_format}
```

* `instruction` (instruction language `th`): จงตอบคำถามต่อไปนี้โดยเลือกข้อที่ถูกต้องที่สุด
* `instruction` (instruction language `en`): Answer the following question by choosing the best option.
* `context_block` (only if the item has context): `{context}\n\n`
* `options_block`: one line per option — `{symbol}. {option_text}`
  * e.g. `A. ...`, `ก. ...`, `๑. ...`, `1. ...`
* `answer_format`:
  * th: ตอบด้วยตัวอักษรของข้อเท่านั้น
  * en: Answer with the option letter only.

## Thinking mode (`thinking=on_th`)

Appends the following to `answer_format` and raises `max_new_tokens` to 768
(all other configs: 32):

```
ให้เหตุผลสั้น ๆ ก่อน แล้วสรุปคำตอบในรูปแบบ "คำตอบ: X"
```

## Few-shot (`shots=5`)

ThaiExam only (per-exam `train` split, 5 examples). Shots are prepended as rendered
examples under the same symbol set and numeral script, each with its answer as a bare
symbol. All other benchmarks fall back to 0-shot and the cell is tagged
`shots_applied: 0`.

## Message format

`messages = [{"role": "user", "content": prompt}]`, rendered with
`tokenizer.apply_chat_template(..., add_generation_prompt=True, tokenize=False)`.
A model without a chat template is refused.

## Decoding

`temperature=0.0, top_p=1.0, seed=0, n=1`, dtype bfloat16 for the whole study.
