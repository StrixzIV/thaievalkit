# ThaiEvalKit report

* git sha: `3febe7e7a3330b4fc5deb04d8a5ee8c4320478ea`
* dtype: `bfloat16` · engine: `vllm` · gpu: `NVIDIA L4`
* prompt_version: `0.1.0`
* pilot run: `True` · subsets seed: `0`
* result rows: 200
* models:
  * `Qwen/Qwen2.5-7B-Instruct` rev `a09a35458c70`
    * multi-token symbols (finding): `{'๑': 2, '๒': 2, '๓': 2, '๔': 2, '๕': 2}`
  * `typhoon-ai/llama3.1-typhoon2-8b-instruct` rev `30e8c65ac393`
    * multi-token symbols (finding): `{'๓': 2, '๔': 2}`

## Scores

| model | config | benchmark | n | accuracy | parse_ok_rate | n_unparsed | accuracy_parseable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-7B-Instruct | C00 | thai_exam | 50 | 0.4800 | 0.9800 | 1 | 0.4898 |
| Qwen/Qwen2.5-7B-Instruct | C01 | thai_exam | 50 | 0.4800 | 1.0000 | 0 | 0.4800 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C00 | thai_exam | 50 | 0.5000 | 1.0000 | 0 | 0.5000 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C01 | thai_exam | 50 | 0.3800 | 1.0000 | 0 | 0.3800 |

## Thai-orthography deltas (primary configs C01–C08, C12–C15)

| model | benchmark | n_configs | acc_min | acc_max | delta_range | argmin | argmax |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Reference-config effects (vs C00)

| model | benchmark | config | accuracy | delta_vs_C00 |
| --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | C00 | 0.48 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | C00 | 0.5 | 0.0 |

## Extraction effect (how much is lost to the parser)

| model | benchmark | strict C00 | thai_aware C06 | lenient C07 | thai_aware_gain | extraction_gain |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | 0.4800 | – | – | – | – |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | 0.5000 | – | – | – | – |

## Ranking stability

* Kendall tau (mean ordering) mean across config pairs: **-1.0**, min: **-1.0**

| model | best rank | worst rank | range | n rankings |
| --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-7B-Instruct | 1 | 2 | 1 | 2 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 1 | 2 | 1 | 2 |

## Variance decomposition

Design: `accuracy ~ model + benchmark + config + model:benchmark` · n_cells=4 · R²=0.590909

| term | df | SS | partial η² | share of total SS |
| --- | --- | --- | --- | --- |
| model | 0 | 0.0000 | 0.0000 | 0.0000 |
| benchmark | 0 | 0.0000 | 0.0000 | 0.0000 |
| config | 1 | 0.0036 | 0.5000 | 0.4091 |
| model_x_benchmark | 0 | 0.0000 | 0.0000 | 0.0000 |
| residual | 1 | 0.0036 | – | 0.4091 |

## Variance floor

# Variance floor — Thai-orthography configs

Range of accuracy movement induced by the primary Thai-orthography configs
(C01–C08, C12–C15) on each benchmark, in points of accuracy.

_No primary-config cells available yet._

## ThaiEval reporting checklist

1. **Prompt language** — instruction/answer-format language (th/en).
2. **Shots** — 0-shot or k-shot, and which split the shots came from.
3. **Option-symbol set** — `A/B/C/D`, `ก/ข/ค/ง`, `๑/๒/๓/๔`, `1/2/3/4`.
4. **Extraction rule** — strict / Thai-aware / lenient, and the parse rate.
5. **Decoding** — temperature, top_p, seed, dtype, max_new_tokens.
6. **Max tokens** — the output token cap (32 generate vs 768 thinking).

