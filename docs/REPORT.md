# ThaiEvalKit report

* git sha: `4932cd75c35a9bc982c554d5677a362deb3b79d8`
* dtype: `bfloat16` · engine: `vllm` · gpu: `NVIDIA L4`
* prompt_version: `0.1.0`
* pilot run: `True` · subsets seed: `0`
* result rows: 157200
* models:
  * `Qwen/Qwen2.5-1.5B-Instruct` rev `989aa7980e4c`
    * multi-token symbols (finding): `{'๑': 2, '๒': 2, '๓': 2, '๔': 2, '๕': 2}`
  * `Qwen/Qwen2.5-7B-Instruct` rev `a09a35458c70`
    * multi-token symbols (finding): `{'๑': 2, '๒': 2, '๓': 2, '๔': 2, '๕': 2}`
  * `meta-llama/Llama-3.1-8B-Instruct` rev `0e9e39f249a1`
    * multi-token symbols (finding): `{'๓': 2, '๔': 2}`
  * `openthaigpt/openthaigpt1.5-7b-instruct` rev `44d757c03171`
    * multi-token symbols (finding): `{'๑': 2, '๒': 2, '๓': 2, '๔': 2, '๕': 2}`
  * `typhoon-ai/llama3.1-typhoon2-8b-instruct` rev `30e8c65ac393`
    * multi-token symbols (finding): `{'๓': 2, '๔': 2}`

## Scores

| model | config | benchmark | n | accuracy | parse_ok_rate | n_unparsed | accuracy_parseable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-1.5B-Instruct | C00 | belebele | 300 | 0.6467 | 0.9933 | 2 | 0.6510 |
| Qwen/Qwen2.5-1.5B-Instruct | C00 | thai_exam | 565 | 0.3558 | 0.9929 | 4 | 0.3583 |
| Qwen/Qwen2.5-1.5B-Instruct | C00 | wisesight | 300 | 0.3333 | 1.0000 | 0 | 0.3333 |
| Qwen/Qwen2.5-1.5B-Instruct | C00 | xcopa | 500 | 0.7140 | 1.0000 | 0 | 0.7140 |
| Qwen/Qwen2.5-1.5B-Instruct | C00 | xnli | 300 | 0.3500 | 1.0000 | 0 | 0.3500 |
| Qwen/Qwen2.5-1.5B-Instruct | C01 | belebele | 300 | 0.5233 | 0.9967 | 1 | 0.5251 |
| Qwen/Qwen2.5-1.5B-Instruct | C01 | thai_exam | 565 | 0.3522 | 0.9965 | 2 | 0.3535 |
| Qwen/Qwen2.5-1.5B-Instruct | C01 | wisesight | 300 | 0.2900 | 0.9800 | 6 | 0.2959 |
| Qwen/Qwen2.5-1.5B-Instruct | C01 | xcopa | 500 | 0.5960 | 0.9660 | 17 | 0.6170 |
| Qwen/Qwen2.5-1.5B-Instruct | C01 | xnli | 300 | 0.3733 | 0.9500 | 15 | 0.3930 |
| Qwen/Qwen2.5-1.5B-Instruct | C02 | belebele | 300 | 0.5433 | 0.9467 | 16 | 0.5739 |
| Qwen/Qwen2.5-1.5B-Instruct | C02 | thai_exam | 565 | 0.3469 | 0.9681 | 18 | 0.3583 |
| Qwen/Qwen2.5-1.5B-Instruct | C02 | wisesight | 300 | 0.3000 | 1.0000 | 0 | 0.3000 |
| Qwen/Qwen2.5-1.5B-Instruct | C02 | xcopa | 500 | 0.6560 | 0.9820 | 9 | 0.6680 |
| Qwen/Qwen2.5-1.5B-Instruct | C02 | xnli | 300 | 0.3733 | 1.0000 | 0 | 0.3733 |
| Qwen/Qwen2.5-1.5B-Instruct | C03 | belebele | 300 | 0.5867 | 0.9767 | 7 | 0.6007 |
| Qwen/Qwen2.5-1.5B-Instruct | C03 | thai_exam | 565 | 0.3416 | 0.9274 | 41 | 0.3683 |
| Qwen/Qwen2.5-1.5B-Instruct | C03 | wisesight | 300 | 0.3100 | 1.0000 | 0 | 0.3100 |
| Qwen/Qwen2.5-1.5B-Instruct | C03 | xcopa | 500 | 0.6900 | 1.0000 | 0 | 0.6900 |
| Qwen/Qwen2.5-1.5B-Instruct | C03 | xnli | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| Qwen/Qwen2.5-1.5B-Instruct | C04 | belebele | 300 | 0.6467 | 0.9933 | 2 | 0.6510 |
| Qwen/Qwen2.5-1.5B-Instruct | C04 | thai_exam | 565 | 0.3646 | 0.9929 | 4 | 0.3672 |
| Qwen/Qwen2.5-1.5B-Instruct | C04 | wisesight | 300 | 0.3333 | 1.0000 | 0 | 0.3333 |
| Qwen/Qwen2.5-1.5B-Instruct | C04 | xcopa | 500 | 0.7160 | 1.0000 | 0 | 0.7160 |
| Qwen/Qwen2.5-1.5B-Instruct | C04 | xnli | 300 | 0.3500 | 1.0000 | 0 | 0.3500 |
| Qwen/Qwen2.5-1.5B-Instruct | C05 | belebele | 300 | 0.6367 | 0.9933 | 2 | 0.6409 |
| Qwen/Qwen2.5-1.5B-Instruct | C05 | thai_exam | 565 | 0.3540 | 0.9947 | 3 | 0.3559 |
| Qwen/Qwen2.5-1.5B-Instruct | C05 | wisesight | 300 | 0.3367 | 1.0000 | 0 | 0.3367 |
| Qwen/Qwen2.5-1.5B-Instruct | C05 | xcopa | 500 | 0.7160 | 1.0000 | 0 | 0.7160 |
| Qwen/Qwen2.5-1.5B-Instruct | C05 | xnli | 300 | 0.3533 | 1.0000 | 0 | 0.3533 |
| Qwen/Qwen2.5-1.5B-Instruct | C06 | belebele | 300 | 0.6467 | 0.9933 | 2 | 0.6510 |
| Qwen/Qwen2.5-1.5B-Instruct | C06 | thai_exam | 565 | 0.3575 | 0.9929 | 4 | 0.3601 |
| Qwen/Qwen2.5-1.5B-Instruct | C06 | wisesight | 300 | 0.3333 | 1.0000 | 0 | 0.3333 |
| Qwen/Qwen2.5-1.5B-Instruct | C06 | xcopa | 500 | 0.7160 | 1.0000 | 0 | 0.7160 |
| Qwen/Qwen2.5-1.5B-Instruct | C06 | xnli | 300 | 0.3500 | 1.0000 | 0 | 0.3500 |
| Qwen/Qwen2.5-1.5B-Instruct | C07 | belebele | 300 | 0.6467 | 0.9933 | 2 | 0.6510 |
| Qwen/Qwen2.5-1.5B-Instruct | C07 | thai_exam | 565 | 0.3575 | 0.9929 | 4 | 0.3601 |
| Qwen/Qwen2.5-1.5B-Instruct | C07 | wisesight | 300 | 0.3333 | 1.0000 | 0 | 0.3333 |
| Qwen/Qwen2.5-1.5B-Instruct | C07 | xcopa | 500 | 0.7160 | 1.0000 | 0 | 0.7160 |
| Qwen/Qwen2.5-1.5B-Instruct | C07 | xnli | 300 | 0.3500 | 1.0000 | 0 | 0.3500 |
| Qwen/Qwen2.5-1.5B-Instruct | C08 | belebele | 300 | 0.2733 | 0.4967 | 151 | 0.5503 |
| Qwen/Qwen2.5-1.5B-Instruct | C08 | thai_exam | 565 | 0.1522 | 0.4212 | 327 | 0.3613 |
| Qwen/Qwen2.5-1.5B-Instruct | C08 | wisesight | 300 | 0.2633 | 0.6533 | 104 | 0.4031 |
| Qwen/Qwen2.5-1.5B-Instruct | C08 | xcopa | 500 | 0.4760 | 0.6940 | 153 | 0.6859 |
| Qwen/Qwen2.5-1.5B-Instruct | C08 | xnli | 300 | 0.1067 | 0.3733 | 188 | 0.2857 |
| Qwen/Qwen2.5-1.5B-Instruct | C09 | belebele | 300 | 0.6500 | 1.0000 | 0 | 0.6500 |
| Qwen/Qwen2.5-1.5B-Instruct | C09 | thai_exam | 565 | 0.3699 | 1.0000 | 0 | 0.3699 |
| Qwen/Qwen2.5-1.5B-Instruct | C09 | wisesight | 300 | 0.3867 | 1.0000 | 0 | 0.3867 |
| Qwen/Qwen2.5-1.5B-Instruct | C09 | xcopa | 500 | 0.6980 | 1.0000 | 0 | 0.6980 |
| Qwen/Qwen2.5-1.5B-Instruct | C09 | xnli | 300 | 0.3567 | 1.0000 | 0 | 0.3567 |
| Qwen/Qwen2.5-1.5B-Instruct | C10 | belebele | 300 | 0.6467 | 0.9933 | 2 | 0.6510 |
| Qwen/Qwen2.5-1.5B-Instruct | C10 | thai_exam | 565 | 0.1593 | 0.7982 | 114 | 0.1996 |
| Qwen/Qwen2.5-1.5B-Instruct | C10 | wisesight | 300 | 0.3333 | 1.0000 | 0 | 0.3333 |
| Qwen/Qwen2.5-1.5B-Instruct | C10 | xcopa | 500 | 0.7140 | 1.0000 | 0 | 0.7140 |
| Qwen/Qwen2.5-1.5B-Instruct | C10 | xnli | 300 | 0.3500 | 1.0000 | 0 | 0.3500 |
| Qwen/Qwen2.5-1.5B-Instruct | C11 | belebele | 300 | 0.6633 | 1.0000 | 0 | 0.6633 |
| Qwen/Qwen2.5-1.5B-Instruct | C11 | thai_exam | 565 | 0.3823 | 0.9982 | 1 | 0.3830 |
| Qwen/Qwen2.5-1.5B-Instruct | C11 | wisesight | 300 | 0.3500 | 1.0000 | 0 | 0.3500 |
| Qwen/Qwen2.5-1.5B-Instruct | C11 | xcopa | 500 | 0.7340 | 1.0000 | 0 | 0.7340 |
| Qwen/Qwen2.5-1.5B-Instruct | C11 | xnli | 300 | 0.3933 | 1.0000 | 0 | 0.3933 |
| Qwen/Qwen2.5-1.5B-Instruct | C12 | belebele | 300 | 0.5200 | 0.9967 | 1 | 0.5217 |
| Qwen/Qwen2.5-1.5B-Instruct | C12 | thai_exam | 565 | 0.3434 | 0.9982 | 1 | 0.3440 |
| Qwen/Qwen2.5-1.5B-Instruct | C12 | wisesight | 300 | 0.2900 | 0.9800 | 6 | 0.2959 |
| Qwen/Qwen2.5-1.5B-Instruct | C12 | xcopa | 500 | 0.5960 | 0.9660 | 17 | 0.6170 |
| Qwen/Qwen2.5-1.5B-Instruct | C12 | xnli | 300 | 0.3733 | 0.9500 | 15 | 0.3930 |
| Qwen/Qwen2.5-1.5B-Instruct | C13 | belebele | 300 | 0.5233 | 0.9967 | 1 | 0.5251 |
| Qwen/Qwen2.5-1.5B-Instruct | C13 | thai_exam | 565 | 0.3469 | 0.9982 | 1 | 0.3475 |
| Qwen/Qwen2.5-1.5B-Instruct | C13 | wisesight | 300 | 0.2900 | 0.9833 | 5 | 0.2949 |
| Qwen/Qwen2.5-1.5B-Instruct | C13 | xcopa | 500 | 0.5960 | 0.9660 | 17 | 0.6170 |
| Qwen/Qwen2.5-1.5B-Instruct | C13 | xnli | 300 | 0.3667 | 0.9533 | 14 | 0.3846 |
| Qwen/Qwen2.5-1.5B-Instruct | C14 | belebele | 300 | 0.5667 | 0.9833 | 5 | 0.5763 |
| Qwen/Qwen2.5-1.5B-Instruct | C14 | thai_exam | 565 | 0.3504 | 0.9752 | 14 | 0.3593 |
| Qwen/Qwen2.5-1.5B-Instruct | C14 | wisesight | 300 | 0.3000 | 1.0000 | 0 | 0.3000 |
| Qwen/Qwen2.5-1.5B-Instruct | C14 | xcopa | 500 | 0.6700 | 0.9980 | 1 | 0.6713 |
| Qwen/Qwen2.5-1.5B-Instruct | C14 | xnli | 300 | 0.3800 | 0.9967 | 1 | 0.3813 |
| Qwen/Qwen2.5-1.5B-Instruct | C15 | belebele | 300 | 0.5333 | 0.9467 | 16 | 0.5634 |
| Qwen/Qwen2.5-1.5B-Instruct | C15 | thai_exam | 565 | 0.3451 | 0.9735 | 15 | 0.3545 |
| Qwen/Qwen2.5-1.5B-Instruct | C15 | wisesight | 300 | 0.3000 | 1.0000 | 0 | 0.3000 |
| Qwen/Qwen2.5-1.5B-Instruct | C15 | xcopa | 500 | 0.6520 | 0.9800 | 10 | 0.6653 |
| Qwen/Qwen2.5-1.5B-Instruct | C15 | xnli | 300 | 0.3733 | 1.0000 | 0 | 0.3733 |
| Qwen/Qwen2.5-7B-Instruct | C00 | belebele | 300 | 0.7733 | 0.9933 | 2 | 0.7785 |
| Qwen/Qwen2.5-7B-Instruct | C00 | thai_exam | 565 | 0.5204 | 0.9947 | 3 | 0.5231 |
| Qwen/Qwen2.5-7B-Instruct | C00 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| Qwen/Qwen2.5-7B-Instruct | C00 | xcopa | 500 | 0.8360 | 0.9960 | 2 | 0.8394 |
| Qwen/Qwen2.5-7B-Instruct | C00 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| Qwen/Qwen2.5-7B-Instruct | C01 | belebele | 300 | 0.7600 | 0.9600 | 12 | 0.7917 |
| Qwen/Qwen2.5-7B-Instruct | C01 | thai_exam | 565 | 0.4761 | 0.9646 | 20 | 0.4936 |
| Qwen/Qwen2.5-7B-Instruct | C01 | wisesight | 300 | 0.4800 | 1.0000 | 0 | 0.4800 |
| Qwen/Qwen2.5-7B-Instruct | C01 | xcopa | 500 | 0.8320 | 1.0000 | 0 | 0.8320 |
| Qwen/Qwen2.5-7B-Instruct | C01 | xnli | 300 | 0.5200 | 1.0000 | 0 | 0.5200 |
| Qwen/Qwen2.5-7B-Instruct | C02 | belebele | 300 | 0.7000 | 0.8900 | 33 | 0.7865 |
| Qwen/Qwen2.5-7B-Instruct | C02 | thai_exam | 565 | 0.4283 | 0.8531 | 83 | 0.5021 |
| Qwen/Qwen2.5-7B-Instruct | C02 | wisesight | 300 | 0.4400 | 0.9967 | 1 | 0.4415 |
| Qwen/Qwen2.5-7B-Instruct | C02 | xcopa | 500 | 0.6260 | 0.7060 | 147 | 0.8867 |
| Qwen/Qwen2.5-7B-Instruct | C02 | xnli | 300 | 0.4733 | 0.9900 | 3 | 0.4781 |
| Qwen/Qwen2.5-7B-Instruct | C03 | belebele | 300 | 0.7567 | 0.9867 | 4 | 0.7669 |
| Qwen/Qwen2.5-7B-Instruct | C03 | thai_exam | 565 | 0.5027 | 0.9929 | 4 | 0.5062 |
| Qwen/Qwen2.5-7B-Instruct | C03 | wisesight | 300 | 0.4533 | 0.9967 | 1 | 0.4548 |
| Qwen/Qwen2.5-7B-Instruct | C03 | xcopa | 500 | 0.8380 | 0.9980 | 1 | 0.8397 |
| Qwen/Qwen2.5-7B-Instruct | C03 | xnli | 300 | 0.4867 | 0.9967 | 1 | 0.4883 |
| Qwen/Qwen2.5-7B-Instruct | C04 | belebele | 300 | 0.7733 | 0.9933 | 2 | 0.7785 |
| Qwen/Qwen2.5-7B-Instruct | C04 | thai_exam | 565 | 0.5168 | 0.9947 | 3 | 0.5196 |
| Qwen/Qwen2.5-7B-Instruct | C04 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| Qwen/Qwen2.5-7B-Instruct | C04 | xcopa | 500 | 0.8400 | 0.9960 | 2 | 0.8434 |
| Qwen/Qwen2.5-7B-Instruct | C04 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| Qwen/Qwen2.5-7B-Instruct | C05 | belebele | 300 | 0.7767 | 0.9933 | 2 | 0.7819 |
| Qwen/Qwen2.5-7B-Instruct | C05 | thai_exam | 565 | 0.4938 | 0.9947 | 3 | 0.4964 |
| Qwen/Qwen2.5-7B-Instruct | C05 | wisesight | 300 | 0.4533 | 1.0000 | 0 | 0.4533 |
| Qwen/Qwen2.5-7B-Instruct | C05 | xcopa | 500 | 0.8380 | 0.9940 | 3 | 0.8431 |
| Qwen/Qwen2.5-7B-Instruct | C05 | xnli | 300 | 0.5167 | 1.0000 | 0 | 0.5167 |
| Qwen/Qwen2.5-7B-Instruct | C06 | belebele | 300 | 0.7733 | 0.9933 | 2 | 0.7785 |
| Qwen/Qwen2.5-7B-Instruct | C06 | thai_exam | 565 | 0.5186 | 0.9947 | 3 | 0.5214 |
| Qwen/Qwen2.5-7B-Instruct | C06 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| Qwen/Qwen2.5-7B-Instruct | C06 | xcopa | 500 | 0.8380 | 0.9940 | 3 | 0.8431 |
| Qwen/Qwen2.5-7B-Instruct | C06 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| Qwen/Qwen2.5-7B-Instruct | C07 | belebele | 300 | 0.7733 | 0.9933 | 2 | 0.7785 |
| Qwen/Qwen2.5-7B-Instruct | C07 | thai_exam | 565 | 0.5186 | 0.9947 | 3 | 0.5214 |
| Qwen/Qwen2.5-7B-Instruct | C07 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| Qwen/Qwen2.5-7B-Instruct | C07 | xcopa | 500 | 0.8380 | 0.9940 | 3 | 0.8431 |
| Qwen/Qwen2.5-7B-Instruct | C07 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| Qwen/Qwen2.5-7B-Instruct | C08 | belebele | 300 | 0.7700 | 0.9967 | 1 | 0.7726 |
| Qwen/Qwen2.5-7B-Instruct | C08 | thai_exam | 565 | 0.5257 | 0.9540 | 26 | 0.5510 |
| Qwen/Qwen2.5-7B-Instruct | C08 | wisesight | 300 | 0.4800 | 0.9933 | 2 | 0.4832 |
| Qwen/Qwen2.5-7B-Instruct | C08 | xcopa | 500 | 0.8020 | 0.9800 | 10 | 0.8184 |
| Qwen/Qwen2.5-7B-Instruct | C08 | xnli | 300 | 0.5733 | 1.0000 | 0 | 0.5733 |
| Qwen/Qwen2.5-7B-Instruct | C09 | belebele | 300 | 0.7867 | 1.0000 | 0 | 0.7867 |
| Qwen/Qwen2.5-7B-Instruct | C09 | thai_exam | 565 | 0.5080 | 0.9982 | 1 | 0.5089 |
| Qwen/Qwen2.5-7B-Instruct | C09 | wisesight | 300 | 0.4433 | 1.0000 | 0 | 0.4433 |
| Qwen/Qwen2.5-7B-Instruct | C09 | xcopa | 500 | 0.8380 | 0.9820 | 9 | 0.8534 |
| Qwen/Qwen2.5-7B-Instruct | C09 | xnli | 300 | 0.5333 | 1.0000 | 0 | 0.5333 |
| Qwen/Qwen2.5-7B-Instruct | C10 | belebele | 300 | 0.7733 | 0.9933 | 2 | 0.7785 |
| Qwen/Qwen2.5-7B-Instruct | C10 | thai_exam | 565 | 0.3080 | 0.6832 | 179 | 0.4508 |
| Qwen/Qwen2.5-7B-Instruct | C10 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| Qwen/Qwen2.5-7B-Instruct | C10 | xcopa | 500 | 0.8360 | 0.9960 | 2 | 0.8394 |
| Qwen/Qwen2.5-7B-Instruct | C10 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| Qwen/Qwen2.5-7B-Instruct | C11 | belebele | 300 | 0.8200 | 0.9967 | 1 | 0.8227 |
| Qwen/Qwen2.5-7B-Instruct | C11 | thai_exam | 565 | 0.4867 | 0.9965 | 2 | 0.4885 |
| Qwen/Qwen2.5-7B-Instruct | C11 | wisesight | 300 | 0.4567 | 1.0000 | 0 | 0.4567 |
| Qwen/Qwen2.5-7B-Instruct | C11 | xcopa | 500 | 0.8240 | 0.9940 | 3 | 0.8290 |
| Qwen/Qwen2.5-7B-Instruct | C11 | xnli | 300 | 0.5067 | 1.0000 | 0 | 0.5067 |
| Qwen/Qwen2.5-7B-Instruct | C12 | belebele | 300 | 0.7600 | 0.9600 | 12 | 0.7917 |
| Qwen/Qwen2.5-7B-Instruct | C12 | thai_exam | 565 | 0.4814 | 0.9664 | 19 | 0.4982 |
| Qwen/Qwen2.5-7B-Instruct | C12 | wisesight | 300 | 0.4800 | 1.0000 | 0 | 0.4800 |
| Qwen/Qwen2.5-7B-Instruct | C12 | xcopa | 500 | 0.8320 | 1.0000 | 0 | 0.8320 |
| Qwen/Qwen2.5-7B-Instruct | C12 | xnli | 300 | 0.5200 | 1.0000 | 0 | 0.5200 |
| Qwen/Qwen2.5-7B-Instruct | C13 | belebele | 300 | 0.7500 | 0.9600 | 12 | 0.7812 |
| Qwen/Qwen2.5-7B-Instruct | C13 | thai_exam | 565 | 0.4708 | 0.9699 | 17 | 0.4854 |
| Qwen/Qwen2.5-7B-Instruct | C13 | wisesight | 300 | 0.4733 | 1.0000 | 0 | 0.4733 |
| Qwen/Qwen2.5-7B-Instruct | C13 | xcopa | 500 | 0.8380 | 1.0000 | 0 | 0.8380 |
| Qwen/Qwen2.5-7B-Instruct | C13 | xnli | 300 | 0.5233 | 1.0000 | 0 | 0.5233 |
| Qwen/Qwen2.5-7B-Instruct | C14 | belebele | 300 | 0.7700 | 0.9700 | 9 | 0.7938 |
| Qwen/Qwen2.5-7B-Instruct | C14 | thai_exam | 565 | 0.4850 | 0.9911 | 5 | 0.4893 |
| Qwen/Qwen2.5-7B-Instruct | C14 | wisesight | 300 | 0.4367 | 1.0000 | 0 | 0.4367 |
| Qwen/Qwen2.5-7B-Instruct | C14 | xcopa | 500 | 0.8400 | 1.0000 | 0 | 0.8400 |
| Qwen/Qwen2.5-7B-Instruct | C14 | xnli | 300 | 0.4700 | 1.0000 | 0 | 0.4700 |
| Qwen/Qwen2.5-7B-Instruct | C15 | belebele | 300 | 0.7000 | 0.8900 | 33 | 0.7865 |
| Qwen/Qwen2.5-7B-Instruct | C15 | thai_exam | 565 | 0.4319 | 0.8460 | 87 | 0.5105 |
| Qwen/Qwen2.5-7B-Instruct | C15 | wisesight | 300 | 0.4367 | 0.9967 | 1 | 0.4381 |
| Qwen/Qwen2.5-7B-Instruct | C15 | xcopa | 500 | 0.6280 | 0.7100 | 145 | 0.8845 |
| Qwen/Qwen2.5-7B-Instruct | C15 | xnli | 300 | 0.4667 | 0.9900 | 3 | 0.4714 |
| meta-llama/Llama-3.1-8B-Instruct | C00 | belebele | 300 | 0.6500 | 1.0000 | 0 | 0.6500 |
| meta-llama/Llama-3.1-8B-Instruct | C00 | thai_exam | 565 | 0.3416 | 0.9911 | 5 | 0.3446 |
| meta-llama/Llama-3.1-8B-Instruct | C00 | wisesight | 300 | 0.4133 | 0.9967 | 1 | 0.4147 |
| meta-llama/Llama-3.1-8B-Instruct | C00 | xcopa | 500 | 0.7420 | 0.9980 | 1 | 0.7435 |
| meta-llama/Llama-3.1-8B-Instruct | C00 | xnli | 300 | 0.3833 | 0.9833 | 5 | 0.3898 |
| meta-llama/Llama-3.1-8B-Instruct | C01 | belebele | 300 | 0.6067 | 1.0000 | 0 | 0.6067 |
| meta-llama/Llama-3.1-8B-Instruct | C01 | thai_exam | 565 | 0.3451 | 0.9965 | 2 | 0.3464 |
| meta-llama/Llama-3.1-8B-Instruct | C01 | wisesight | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| meta-llama/Llama-3.1-8B-Instruct | C01 | xcopa | 500 | 0.6160 | 1.0000 | 0 | 0.6160 |
| meta-llama/Llama-3.1-8B-Instruct | C01 | xnli | 300 | 0.4233 | 1.0000 | 0 | 0.4233 |
| meta-llama/Llama-3.1-8B-Instruct | C02 | belebele | 300 | 0.3467 | 0.5867 | 124 | 0.5909 |
| meta-llama/Llama-3.1-8B-Instruct | C02 | thai_exam | 565 | 0.2195 | 0.5575 | 250 | 0.3937 |
| meta-llama/Llama-3.1-8B-Instruct | C02 | wisesight | 300 | 0.1667 | 0.4400 | 168 | 0.3788 |
| meta-llama/Llama-3.1-8B-Instruct | C02 | xcopa | 500 | 0.5780 | 0.9680 | 16 | 0.5971 |
| meta-llama/Llama-3.1-8B-Instruct | C02 | xnli | 300 | 0.3400 | 0.7933 | 62 | 0.4286 |
| meta-llama/Llama-3.1-8B-Instruct | C03 | belebele | 300 | 0.6267 | 0.9800 | 6 | 0.6395 |
| meta-llama/Llama-3.1-8B-Instruct | C03 | thai_exam | 565 | 0.3770 | 0.9381 | 35 | 0.4019 |
| meta-llama/Llama-3.1-8B-Instruct | C03 | wisesight | 300 | 0.4067 | 0.9800 | 6 | 0.4150 |
| meta-llama/Llama-3.1-8B-Instruct | C03 | xcopa | 500 | 0.6740 | 0.9960 | 2 | 0.6767 |
| meta-llama/Llama-3.1-8B-Instruct | C03 | xnli | 300 | 0.3767 | 0.9767 | 7 | 0.3857 |
| meta-llama/Llama-3.1-8B-Instruct | C04 | belebele | 300 | 0.6500 | 1.0000 | 0 | 0.6500 |
| meta-llama/Llama-3.1-8B-Instruct | C04 | thai_exam | 565 | 0.3398 | 0.9876 | 7 | 0.3441 |
| meta-llama/Llama-3.1-8B-Instruct | C04 | wisesight | 300 | 0.4133 | 0.9967 | 1 | 0.4147 |
| meta-llama/Llama-3.1-8B-Instruct | C04 | xcopa | 500 | 0.7420 | 0.9980 | 1 | 0.7435 |
| meta-llama/Llama-3.1-8B-Instruct | C04 | xnli | 300 | 0.3833 | 0.9833 | 5 | 0.3898 |
| meta-llama/Llama-3.1-8B-Instruct | C05 | belebele | 300 | 0.6433 | 1.0000 | 0 | 0.6433 |
| meta-llama/Llama-3.1-8B-Instruct | C05 | thai_exam | 565 | 0.3381 | 0.9841 | 9 | 0.3435 |
| meta-llama/Llama-3.1-8B-Instruct | C05 | wisesight | 300 | 0.4100 | 0.9967 | 1 | 0.4114 |
| meta-llama/Llama-3.1-8B-Instruct | C05 | xcopa | 500 | 0.7420 | 0.9980 | 1 | 0.7435 |
| meta-llama/Llama-3.1-8B-Instruct | C05 | xnli | 300 | 0.3767 | 0.9800 | 6 | 0.3844 |
| meta-llama/Llama-3.1-8B-Instruct | C06 | belebele | 300 | 0.6500 | 1.0000 | 0 | 0.6500 |
| meta-llama/Llama-3.1-8B-Instruct | C06 | thai_exam | 565 | 0.3416 | 0.9911 | 5 | 0.3446 |
| meta-llama/Llama-3.1-8B-Instruct | C06 | wisesight | 300 | 0.4133 | 0.9967 | 1 | 0.4147 |
| meta-llama/Llama-3.1-8B-Instruct | C06 | xcopa | 500 | 0.7420 | 0.9980 | 1 | 0.7435 |
| meta-llama/Llama-3.1-8B-Instruct | C06 | xnli | 300 | 0.3867 | 0.9900 | 3 | 0.3906 |
| meta-llama/Llama-3.1-8B-Instruct | C07 | belebele | 300 | 0.6500 | 1.0000 | 0 | 0.6500 |
| meta-llama/Llama-3.1-8B-Instruct | C07 | thai_exam | 565 | 0.3434 | 0.9929 | 4 | 0.3458 |
| meta-llama/Llama-3.1-8B-Instruct | C07 | wisesight | 300 | 0.4133 | 0.9967 | 1 | 0.4147 |
| meta-llama/Llama-3.1-8B-Instruct | C07 | xcopa | 500 | 0.7420 | 0.9980 | 1 | 0.7435 |
| meta-llama/Llama-3.1-8B-Instruct | C07 | xnli | 300 | 0.3867 | 0.9900 | 3 | 0.3906 |
| meta-llama/Llama-3.1-8B-Instruct | C08 | belebele | 300 | 0.6367 | 0.8400 | 48 | 0.7579 |
| meta-llama/Llama-3.1-8B-Instruct | C08 | thai_exam | 565 | 0.2690 | 0.6496 | 198 | 0.4142 |
| meta-llama/Llama-3.1-8B-Instruct | C08 | wisesight | 300 | 0.3000 | 0.7267 | 82 | 0.4128 |
| meta-llama/Llama-3.1-8B-Instruct | C08 | xcopa | 500 | 0.6300 | 0.8240 | 88 | 0.7646 |
| meta-llama/Llama-3.1-8B-Instruct | C08 | xnli | 300 | 0.3667 | 0.7067 | 88 | 0.5189 |
| meta-llama/Llama-3.1-8B-Instruct | C09 | belebele | 300 | 0.6967 | 1.0000 | 0 | 0.6967 |
| meta-llama/Llama-3.1-8B-Instruct | C09 | thai_exam | 565 | 0.3664 | 1.0000 | 0 | 0.3664 |
| meta-llama/Llama-3.1-8B-Instruct | C09 | wisesight | 300 | 0.3967 | 1.0000 | 0 | 0.3967 |
| meta-llama/Llama-3.1-8B-Instruct | C09 | xcopa | 500 | 0.7500 | 1.0000 | 0 | 0.7500 |
| meta-llama/Llama-3.1-8B-Instruct | C09 | xnli | 300 | 0.3800 | 1.0000 | 0 | 0.3800 |
| meta-llama/Llama-3.1-8B-Instruct | C10 | belebele | 300 | 0.6367 | 1.0000 | 0 | 0.6367 |
| meta-llama/Llama-3.1-8B-Instruct | C10 | thai_exam | 565 | 0.0513 | 0.2159 | 443 | 0.2377 |
| meta-llama/Llama-3.1-8B-Instruct | C10 | wisesight | 300 | 0.4133 | 0.9967 | 1 | 0.4147 |
| meta-llama/Llama-3.1-8B-Instruct | C10 | xcopa | 500 | 0.7420 | 0.9980 | 1 | 0.7435 |
| meta-llama/Llama-3.1-8B-Instruct | C10 | xnli | 300 | 0.3767 | 0.9800 | 6 | 0.3844 |
| meta-llama/Llama-3.1-8B-Instruct | C11 | belebele | 300 | 0.6733 | 1.0000 | 0 | 0.6733 |
| meta-llama/Llama-3.1-8B-Instruct | C11 | thai_exam | 565 | 0.3363 | 0.9841 | 9 | 0.3417 |
| meta-llama/Llama-3.1-8B-Instruct | C11 | wisesight | 300 | 0.3967 | 0.9967 | 1 | 0.3980 |
| meta-llama/Llama-3.1-8B-Instruct | C11 | xcopa | 500 | 0.7440 | 0.9980 | 1 | 0.7455 |
| meta-llama/Llama-3.1-8B-Instruct | C11 | xnli | 300 | 0.3500 | 0.9867 | 4 | 0.3547 |
| meta-llama/Llama-3.1-8B-Instruct | C12 | belebele | 300 | 0.6100 | 1.0000 | 0 | 0.6100 |
| meta-llama/Llama-3.1-8B-Instruct | C12 | thai_exam | 565 | 0.3451 | 0.9965 | 2 | 0.3464 |
| meta-llama/Llama-3.1-8B-Instruct | C12 | wisesight | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| meta-llama/Llama-3.1-8B-Instruct | C12 | xcopa | 500 | 0.6140 | 1.0000 | 0 | 0.6140 |
| meta-llama/Llama-3.1-8B-Instruct | C12 | xnli | 300 | 0.4167 | 1.0000 | 0 | 0.4167 |
| meta-llama/Llama-3.1-8B-Instruct | C13 | belebele | 300 | 0.6033 | 1.0000 | 0 | 0.6033 |
| meta-llama/Llama-3.1-8B-Instruct | C13 | thai_exam | 565 | 0.3469 | 0.9965 | 2 | 0.3481 |
| meta-llama/Llama-3.1-8B-Instruct | C13 | wisesight | 300 | 0.5033 | 1.0000 | 0 | 0.5033 |
| meta-llama/Llama-3.1-8B-Instruct | C13 | xcopa | 500 | 0.6140 | 1.0000 | 0 | 0.6140 |
| meta-llama/Llama-3.1-8B-Instruct | C13 | xnli | 300 | 0.4067 | 1.0000 | 0 | 0.4067 |
| meta-llama/Llama-3.1-8B-Instruct | C14 | belebele | 300 | 0.6000 | 0.9867 | 4 | 0.6081 |
| meta-llama/Llama-3.1-8B-Instruct | C14 | thai_exam | 565 | 0.3947 | 0.9469 | 30 | 0.4168 |
| meta-llama/Llama-3.1-8B-Instruct | C14 | wisesight | 300 | 0.4467 | 0.9433 | 17 | 0.4735 |
| meta-llama/Llama-3.1-8B-Instruct | C14 | xcopa | 500 | 0.6000 | 0.9980 | 1 | 0.6012 |
| meta-llama/Llama-3.1-8B-Instruct | C14 | xnli | 300 | 0.3833 | 0.9433 | 17 | 0.4064 |
| meta-llama/Llama-3.1-8B-Instruct | C15 | belebele | 300 | 0.3433 | 0.5833 | 125 | 0.5886 |
| meta-llama/Llama-3.1-8B-Instruct | C15 | thai_exam | 565 | 0.2230 | 0.5504 | 254 | 0.4051 |
| meta-llama/Llama-3.1-8B-Instruct | C15 | wisesight | 300 | 0.1700 | 0.4433 | 167 | 0.3835 |
| meta-llama/Llama-3.1-8B-Instruct | C15 | xcopa | 500 | 0.5720 | 0.9660 | 17 | 0.5921 |
| meta-llama/Llama-3.1-8B-Instruct | C15 | xnli | 300 | 0.3333 | 0.7800 | 66 | 0.4274 |
| openthaigpt/openthaigpt1.5-7b-instruct | C00 | belebele | 300 | 0.7600 | 1.0000 | 0 | 0.7600 |
| openthaigpt/openthaigpt1.5-7b-instruct | C00 | thai_exam | 565 | 0.5221 | 0.9982 | 1 | 0.5231 |
| openthaigpt/openthaigpt1.5-7b-instruct | C00 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| openthaigpt/openthaigpt1.5-7b-instruct | C00 | xcopa | 500 | 0.8460 | 1.0000 | 0 | 0.8460 |
| openthaigpt/openthaigpt1.5-7b-instruct | C00 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| openthaigpt/openthaigpt1.5-7b-instruct | C01 | belebele | 300 | 0.7433 | 0.9400 | 18 | 0.7908 |
| openthaigpt/openthaigpt1.5-7b-instruct | C01 | thai_exam | 565 | 0.4973 | 0.9593 | 23 | 0.5184 |
| openthaigpt/openthaigpt1.5-7b-instruct | C01 | wisesight | 300 | 0.4633 | 1.0000 | 0 | 0.4633 |
| openthaigpt/openthaigpt1.5-7b-instruct | C01 | xcopa | 500 | 0.8420 | 0.9980 | 1 | 0.8437 |
| openthaigpt/openthaigpt1.5-7b-instruct | C01 | xnli | 300 | 0.4900 | 1.0000 | 0 | 0.4900 |
| openthaigpt/openthaigpt1.5-7b-instruct | C02 | belebele | 300 | 0.3800 | 0.5033 | 149 | 0.7550 |
| openthaigpt/openthaigpt1.5-7b-instruct | C02 | thai_exam | 565 | 0.3239 | 0.6212 | 214 | 0.5214 |
| openthaigpt/openthaigpt1.5-7b-instruct | C02 | wisesight | 300 | 0.4100 | 0.9733 | 8 | 0.4212 |
| openthaigpt/openthaigpt1.5-7b-instruct | C02 | xcopa | 500 | 0.2860 | 0.3260 | 337 | 0.8773 |
| openthaigpt/openthaigpt1.5-7b-instruct | C02 | xnli | 300 | 0.4300 | 0.9300 | 21 | 0.4624 |
| openthaigpt/openthaigpt1.5-7b-instruct | C03 | belebele | 300 | 0.7667 | 0.9900 | 3 | 0.7744 |
| openthaigpt/openthaigpt1.5-7b-instruct | C03 | thai_exam | 565 | 0.5186 | 0.9965 | 2 | 0.5204 |
| openthaigpt/openthaigpt1.5-7b-instruct | C03 | wisesight | 300 | 0.4267 | 1.0000 | 0 | 0.4267 |
| openthaigpt/openthaigpt1.5-7b-instruct | C03 | xcopa | 500 | 0.8340 | 1.0000 | 0 | 0.8340 |
| openthaigpt/openthaigpt1.5-7b-instruct | C03 | xnli | 300 | 0.4933 | 1.0000 | 0 | 0.4933 |
| openthaigpt/openthaigpt1.5-7b-instruct | C04 | belebele | 300 | 0.7600 | 1.0000 | 0 | 0.7600 |
| openthaigpt/openthaigpt1.5-7b-instruct | C04 | thai_exam | 565 | 0.5221 | 0.9982 | 1 | 0.5231 |
| openthaigpt/openthaigpt1.5-7b-instruct | C04 | wisesight | 300 | 0.4467 | 1.0000 | 0 | 0.4467 |
| openthaigpt/openthaigpt1.5-7b-instruct | C04 | xcopa | 500 | 0.8460 | 1.0000 | 0 | 0.8460 |
| openthaigpt/openthaigpt1.5-7b-instruct | C04 | xnli | 300 | 0.5100 | 1.0000 | 0 | 0.5100 |
| openthaigpt/openthaigpt1.5-7b-instruct | C05 | belebele | 300 | 0.7633 | 1.0000 | 0 | 0.7633 |
| openthaigpt/openthaigpt1.5-7b-instruct | C05 | thai_exam | 565 | 0.5062 | 0.9982 | 1 | 0.5071 |
| openthaigpt/openthaigpt1.5-7b-instruct | C05 | wisesight | 300 | 0.4467 | 1.0000 | 0 | 0.4467 |
| openthaigpt/openthaigpt1.5-7b-instruct | C05 | xcopa | 500 | 0.8440 | 0.9980 | 1 | 0.8457 |
| openthaigpt/openthaigpt1.5-7b-instruct | C05 | xnli | 300 | 0.5167 | 1.0000 | 0 | 0.5167 |
| openthaigpt/openthaigpt1.5-7b-instruct | C06 | belebele | 300 | 0.7600 | 1.0000 | 0 | 0.7600 |
| openthaigpt/openthaigpt1.5-7b-instruct | C06 | thai_exam | 565 | 0.5221 | 0.9982 | 1 | 0.5231 |
| openthaigpt/openthaigpt1.5-7b-instruct | C06 | wisesight | 300 | 0.4467 | 1.0000 | 0 | 0.4467 |
| openthaigpt/openthaigpt1.5-7b-instruct | C06 | xcopa | 500 | 0.8440 | 0.9980 | 1 | 0.8457 |
| openthaigpt/openthaigpt1.5-7b-instruct | C06 | xnli | 300 | 0.5100 | 1.0000 | 0 | 0.5100 |
| openthaigpt/openthaigpt1.5-7b-instruct | C07 | belebele | 300 | 0.7600 | 1.0000 | 0 | 0.7600 |
| openthaigpt/openthaigpt1.5-7b-instruct | C07 | thai_exam | 565 | 0.5221 | 0.9982 | 1 | 0.5231 |
| openthaigpt/openthaigpt1.5-7b-instruct | C07 | wisesight | 300 | 0.4467 | 1.0000 | 0 | 0.4467 |
| openthaigpt/openthaigpt1.5-7b-instruct | C07 | xcopa | 500 | 0.8440 | 0.9980 | 1 | 0.8457 |
| openthaigpt/openthaigpt1.5-7b-instruct | C07 | xnli | 300 | 0.5100 | 1.0000 | 0 | 0.5100 |
| openthaigpt/openthaigpt1.5-7b-instruct | C08 | belebele | 300 | 0.6867 | 0.8633 | 41 | 0.7954 |
| openthaigpt/openthaigpt1.5-7b-instruct | C08 | thai_exam | 565 | 0.4177 | 0.7451 | 144 | 0.5606 |
| openthaigpt/openthaigpt1.5-7b-instruct | C08 | wisesight | 300 | 0.3933 | 0.8433 | 47 | 0.4664 |
| openthaigpt/openthaigpt1.5-7b-instruct | C08 | xcopa | 500 | 0.7860 | 0.9400 | 30 | 0.8362 |
| openthaigpt/openthaigpt1.5-7b-instruct | C08 | xnli | 300 | 0.5433 | 0.9267 | 22 | 0.5863 |
| openthaigpt/openthaigpt1.5-7b-instruct | C09 | belebele | 300 | 0.7767 | 1.0000 | 0 | 0.7767 |
| openthaigpt/openthaigpt1.5-7b-instruct | C09 | thai_exam | 565 | 0.5274 | 1.0000 | 0 | 0.5274 |
| openthaigpt/openthaigpt1.5-7b-instruct | C09 | wisesight | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| openthaigpt/openthaigpt1.5-7b-instruct | C09 | xcopa | 500 | 0.8540 | 0.9920 | 4 | 0.8609 |
| openthaigpt/openthaigpt1.5-7b-instruct | C09 | xnli | 300 | 0.5167 | 1.0000 | 0 | 0.5167 |
| openthaigpt/openthaigpt1.5-7b-instruct | C10 | belebele | 300 | 0.7533 | 1.0000 | 0 | 0.7533 |
| openthaigpt/openthaigpt1.5-7b-instruct | C10 | thai_exam | 565 | 0.3504 | 0.8389 | 91 | 0.4177 |
| openthaigpt/openthaigpt1.5-7b-instruct | C10 | wisesight | 300 | 0.4500 | 1.0000 | 0 | 0.4500 |
| openthaigpt/openthaigpt1.5-7b-instruct | C10 | xcopa | 500 | 0.8460 | 1.0000 | 0 | 0.8460 |
| openthaigpt/openthaigpt1.5-7b-instruct | C10 | xnli | 300 | 0.5133 | 1.0000 | 0 | 0.5133 |
| openthaigpt/openthaigpt1.5-7b-instruct | C11 | belebele | 300 | 0.8000 | 0.9933 | 2 | 0.8054 |
| openthaigpt/openthaigpt1.5-7b-instruct | C11 | thai_exam | 565 | 0.5097 | 0.9982 | 1 | 0.5106 |
| openthaigpt/openthaigpt1.5-7b-instruct | C11 | wisesight | 300 | 0.4333 | 1.0000 | 0 | 0.4333 |
| openthaigpt/openthaigpt1.5-7b-instruct | C11 | xcopa | 500 | 0.8380 | 1.0000 | 0 | 0.8380 |
| openthaigpt/openthaigpt1.5-7b-instruct | C11 | xnli | 300 | 0.4867 | 1.0000 | 0 | 0.4867 |
| openthaigpt/openthaigpt1.5-7b-instruct | C12 | belebele | 300 | 0.7433 | 0.9367 | 19 | 0.7936 |
| openthaigpt/openthaigpt1.5-7b-instruct | C12 | thai_exam | 565 | 0.4956 | 0.9575 | 24 | 0.5176 |
| openthaigpt/openthaigpt1.5-7b-instruct | C12 | wisesight | 300 | 0.4633 | 1.0000 | 0 | 0.4633 |
| openthaigpt/openthaigpt1.5-7b-instruct | C12 | xcopa | 500 | 0.8420 | 0.9980 | 1 | 0.8437 |
| openthaigpt/openthaigpt1.5-7b-instruct | C12 | xnli | 300 | 0.4900 | 1.0000 | 0 | 0.4900 |
| openthaigpt/openthaigpt1.5-7b-instruct | C13 | belebele | 300 | 0.7433 | 0.9400 | 18 | 0.7908 |
| openthaigpt/openthaigpt1.5-7b-instruct | C13 | thai_exam | 565 | 0.4867 | 0.9611 | 22 | 0.5064 |
| openthaigpt/openthaigpt1.5-7b-instruct | C13 | wisesight | 300 | 0.4700 | 1.0000 | 0 | 0.4700 |
| openthaigpt/openthaigpt1.5-7b-instruct | C13 | xcopa | 500 | 0.8440 | 0.9980 | 1 | 0.8457 |
| openthaigpt/openthaigpt1.5-7b-instruct | C13 | xnli | 300 | 0.4933 | 1.0000 | 0 | 0.4933 |
| openthaigpt/openthaigpt1.5-7b-instruct | C14 | belebele | 300 | 0.7567 | 0.9567 | 13 | 0.7909 |
| openthaigpt/openthaigpt1.5-7b-instruct | C14 | thai_exam | 565 | 0.4814 | 0.9717 | 16 | 0.4954 |
| openthaigpt/openthaigpt1.5-7b-instruct | C14 | wisesight | 300 | 0.4233 | 1.0000 | 0 | 0.4233 |
| openthaigpt/openthaigpt1.5-7b-instruct | C14 | xcopa | 500 | 0.8320 | 0.9980 | 1 | 0.8337 |
| openthaigpt/openthaigpt1.5-7b-instruct | C14 | xnli | 300 | 0.4600 | 1.0000 | 0 | 0.4600 |
| openthaigpt/openthaigpt1.5-7b-instruct | C15 | belebele | 300 | 0.3900 | 0.5033 | 149 | 0.7748 |
| openthaigpt/openthaigpt1.5-7b-instruct | C15 | thai_exam | 565 | 0.3292 | 0.6035 | 224 | 0.5455 |
| openthaigpt/openthaigpt1.5-7b-instruct | C15 | wisesight | 300 | 0.4033 | 0.9733 | 8 | 0.4144 |
| openthaigpt/openthaigpt1.5-7b-instruct | C15 | xcopa | 500 | 0.2800 | 0.3200 | 340 | 0.8750 |
| openthaigpt/openthaigpt1.5-7b-instruct | C15 | xnli | 300 | 0.4267 | 0.9300 | 21 | 0.4588 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C00 | belebele | 300 | 0.6967 | 1.0000 | 0 | 0.6967 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C00 | thai_exam | 565 | 0.4159 | 0.9929 | 4 | 0.4189 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C00 | wisesight | 300 | 0.4400 | 1.0000 | 0 | 0.4400 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C00 | xcopa | 500 | 0.7880 | 1.0000 | 0 | 0.7880 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C00 | xnli | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C01 | belebele | 300 | 0.5800 | 1.0000 | 0 | 0.5800 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C01 | thai_exam | 565 | 0.3540 | 0.9699 | 17 | 0.3650 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C01 | wisesight | 300 | 0.4900 | 1.0000 | 0 | 0.4900 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C01 | xcopa | 500 | 0.7540 | 1.0000 | 0 | 0.7540 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C01 | xnli | 300 | 0.4467 | 1.0000 | 0 | 0.4467 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C02 | belebele | 300 | 0.2533 | 0.3933 | 182 | 0.6441 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C02 | thai_exam | 565 | 0.1398 | 0.3381 | 374 | 0.4136 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C02 | wisesight | 300 | 0.2867 | 0.5167 | 145 | 0.5548 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C02 | xcopa | 500 | 0.6460 | 1.0000 | 0 | 0.6460 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C02 | xnli | 300 | 0.1500 | 0.3067 | 208 | 0.4891 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C03 | belebele | 300 | 0.3567 | 0.5767 | 127 | 0.6185 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C03 | thai_exam | 565 | 0.3345 | 0.7929 | 117 | 0.4219 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C03 | wisesight | 300 | 0.5100 | 1.0000 | 0 | 0.5100 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C03 | xcopa | 500 | 0.7200 | 0.9960 | 2 | 0.7229 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C03 | xnli | 300 | 0.4733 | 0.9867 | 4 | 0.4797 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C04 | belebele | 300 | 0.6967 | 1.0000 | 0 | 0.6967 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C04 | thai_exam | 565 | 0.4177 | 0.9929 | 4 | 0.4207 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C04 | wisesight | 300 | 0.4400 | 1.0000 | 0 | 0.4400 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C04 | xcopa | 500 | 0.7880 | 1.0000 | 0 | 0.7880 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C04 | xnli | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C05 | belebele | 300 | 0.7033 | 1.0000 | 0 | 0.7033 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C05 | thai_exam | 565 | 0.4142 | 0.9929 | 4 | 0.4171 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C05 | wisesight | 300 | 0.4400 | 1.0000 | 0 | 0.4400 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C05 | xcopa | 500 | 0.7880 | 1.0000 | 0 | 0.7880 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C05 | xnli | 300 | 0.4067 | 1.0000 | 0 | 0.4067 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C06 | belebele | 300 | 0.6967 | 1.0000 | 0 | 0.6967 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C06 | thai_exam | 565 | 0.4159 | 0.9929 | 4 | 0.4189 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C06 | wisesight | 300 | 0.4400 | 1.0000 | 0 | 0.4400 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C06 | xcopa | 500 | 0.7880 | 1.0000 | 0 | 0.7880 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C06 | xnli | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C07 | belebele | 300 | 0.6967 | 1.0000 | 0 | 0.6967 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C07 | thai_exam | 565 | 0.4159 | 0.9929 | 4 | 0.4189 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C07 | wisesight | 300 | 0.4400 | 1.0000 | 0 | 0.4400 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C07 | xcopa | 500 | 0.7880 | 1.0000 | 0 | 0.7880 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C07 | xnli | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C08 | belebele | 300 | 0.5433 | 0.8533 | 44 | 0.6367 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C08 | thai_exam | 565 | 0.3044 | 0.7062 | 166 | 0.4311 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C08 | wisesight | 300 | 0.4100 | 0.9933 | 2 | 0.4128 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C08 | xcopa | 500 | 0.6920 | 0.9120 | 44 | 0.7588 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C08 | xnli | 300 | 0.3667 | 0.9867 | 4 | 0.3716 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C09 | belebele | 300 | 0.6867 | 1.0000 | 0 | 0.6867 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C09 | thai_exam | 565 | 0.4071 | 0.9965 | 2 | 0.4085 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C09 | wisesight | 300 | 0.4333 | 1.0000 | 0 | 0.4333 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C09 | xcopa | 500 | 0.7940 | 1.0000 | 0 | 0.7940 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C09 | xnli | 300 | 0.3967 | 1.0000 | 0 | 0.3967 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C10 | belebele | 300 | 0.6967 | 1.0000 | 0 | 0.6967 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C10 | thai_exam | 565 | 0.3646 | 0.9929 | 4 | 0.3672 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C10 | wisesight | 300 | 0.4433 | 1.0000 | 0 | 0.4433 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C10 | xcopa | 500 | 0.7880 | 1.0000 | 0 | 0.7880 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C10 | xnli | 300 | 0.4200 | 1.0000 | 0 | 0.4200 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C11 | belebele | 300 | 0.7067 | 1.0000 | 0 | 0.7067 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C11 | thai_exam | 565 | 0.3982 | 0.9947 | 3 | 0.4004 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C11 | wisesight | 300 | 0.4400 | 1.0000 | 0 | 0.4400 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C11 | xcopa | 500 | 0.8220 | 1.0000 | 0 | 0.8220 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C11 | xnli | 300 | 0.3933 | 1.0000 | 0 | 0.3933 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C12 | belebele | 300 | 0.5867 | 1.0000 | 0 | 0.5867 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C12 | thai_exam | 565 | 0.3558 | 0.9805 | 11 | 0.3628 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C12 | wisesight | 300 | 0.4867 | 1.0000 | 0 | 0.4867 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C12 | xcopa | 500 | 0.7640 | 1.0000 | 0 | 0.7640 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C12 | xnli | 300 | 0.4467 | 1.0000 | 0 | 0.4467 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C13 | belebele | 300 | 0.5900 | 1.0000 | 0 | 0.5900 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C13 | thai_exam | 565 | 0.3522 | 0.9717 | 16 | 0.3625 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C13 | wisesight | 300 | 0.4733 | 1.0000 | 0 | 0.4733 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C13 | xcopa | 500 | 0.7640 | 1.0000 | 0 | 0.7640 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C13 | xnli | 300 | 0.4567 | 1.0000 | 0 | 0.4567 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C14 | belebele | 300 | 0.4267 | 0.6367 | 109 | 0.6702 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C14 | thai_exam | 565 | 0.3593 | 0.8195 | 102 | 0.4384 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C14 | wisesight | 300 | 0.5567 | 1.0000 | 0 | 0.5567 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C14 | xcopa | 500 | 0.6440 | 1.0000 | 0 | 0.6440 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C14 | xnli | 300 | 0.4033 | 0.9700 | 9 | 0.4158 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C15 | belebele | 300 | 0.2600 | 0.3967 | 181 | 0.6555 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C15 | thai_exam | 565 | 0.1292 | 0.3292 | 379 | 0.3925 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C15 | wisesight | 300 | 0.2900 | 0.5167 | 145 | 0.5613 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C15 | xcopa | 500 | 0.6440 | 1.0000 | 0 | 0.6440 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | C15 | xnli | 300 | 0.1533 | 0.3067 | 208 | 0.5000 |

## Thai-orthography deltas (primary configs C01–C08, C12–C15)

| model | benchmark | n_configs | acc_min | acc_max | delta_range | argmin | argmax |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-1.5B-Instruct | belebele | 12 | 0.2733 | 0.6467 | 0.3733 | C08 | C04 |
| Qwen/Qwen2.5-1.5B-Instruct | thai_exam | 12 | 0.1522 | 0.3646 | 0.2124 | C08 | C04 |
| Qwen/Qwen2.5-1.5B-Instruct | wisesight | 12 | 0.2633 | 0.3367 | 0.0733 | C08 | C05 |
| Qwen/Qwen2.5-1.5B-Instruct | xcopa | 12 | 0.4760 | 0.7160 | 0.2400 | C08 | C04 |
| Qwen/Qwen2.5-1.5B-Instruct | xnli | 12 | 0.1067 | 0.4200 | 0.3133 | C08 | C03 |
| Qwen/Qwen2.5-7B-Instruct | belebele | 12 | 0.7000 | 0.7767 | 0.0767 | C02 | C05 |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | 12 | 0.4283 | 0.5257 | 0.0973 | C02 | C08 |
| Qwen/Qwen2.5-7B-Instruct | wisesight | 12 | 0.4367 | 0.4800 | 0.0433 | C14 | C01 |
| Qwen/Qwen2.5-7B-Instruct | xcopa | 12 | 0.6260 | 0.8400 | 0.2140 | C02 | C04 |
| Qwen/Qwen2.5-7B-Instruct | xnli | 12 | 0.4667 | 0.5733 | 0.1067 | C15 | C08 |
| meta-llama/Llama-3.1-8B-Instruct | belebele | 12 | 0.3433 | 0.6500 | 0.3067 | C15 | C04 |
| meta-llama/Llama-3.1-8B-Instruct | thai_exam | 12 | 0.2195 | 0.3947 | 0.1752 | C02 | C14 |
| meta-llama/Llama-3.1-8B-Instruct | wisesight | 12 | 0.1667 | 0.5133 | 0.3467 | C02 | C01 |
| meta-llama/Llama-3.1-8B-Instruct | xcopa | 12 | 0.5720 | 0.7420 | 0.1700 | C15 | C04 |
| meta-llama/Llama-3.1-8B-Instruct | xnli | 12 | 0.3333 | 0.4233 | 0.0900 | C15 | C01 |
| openthaigpt/openthaigpt1.5-7b-instruct | belebele | 12 | 0.3800 | 0.7667 | 0.3867 | C02 | C03 |
| openthaigpt/openthaigpt1.5-7b-instruct | thai_exam | 12 | 0.3239 | 0.5221 | 0.1982 | C02 | C04 |
| openthaigpt/openthaigpt1.5-7b-instruct | wisesight | 12 | 0.3933 | 0.4700 | 0.0767 | C08 | C13 |
| openthaigpt/openthaigpt1.5-7b-instruct | xcopa | 12 | 0.2800 | 0.8460 | 0.5660 | C15 | C04 |
| openthaigpt/openthaigpt1.5-7b-instruct | xnli | 12 | 0.4267 | 0.5433 | 0.1167 | C15 | C08 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | belebele | 12 | 0.2533 | 0.7033 | 0.4500 | C02 | C05 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | 12 | 0.1292 | 0.4177 | 0.2885 | C15 | C04 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | wisesight | 12 | 0.2867 | 0.5567 | 0.2700 | C02 | C14 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xcopa | 12 | 0.6440 | 0.7880 | 0.1440 | C14 | C04 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xnli | 12 | 0.1500 | 0.4733 | 0.3233 | C02 | C03 |

## Reference-config effects (vs C00)

| model | benchmark | config | accuracy | delta_vs_C00 |
| --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-1.5B-Instruct | belebele | C00 | 0.646667 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | belebele | C09 | 0.65 | 0.003333 |
| Qwen/Qwen2.5-1.5B-Instruct | belebele | C10 | 0.646667 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | belebele | C11 | 0.663333 | 0.016667 |
| Qwen/Qwen2.5-1.5B-Instruct | thai_exam | C00 | 0.355752 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | thai_exam | C09 | 0.369912 | 0.014159 |
| Qwen/Qwen2.5-1.5B-Instruct | thai_exam | C10 | 0.159292 | -0.19646 |
| Qwen/Qwen2.5-1.5B-Instruct | thai_exam | C11 | 0.382301 | 0.026549 |
| Qwen/Qwen2.5-1.5B-Instruct | wisesight | C00 | 0.333333 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | wisesight | C09 | 0.386667 | 0.053333 |
| Qwen/Qwen2.5-1.5B-Instruct | wisesight | C10 | 0.333333 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | wisesight | C11 | 0.35 | 0.016667 |
| Qwen/Qwen2.5-1.5B-Instruct | xcopa | C00 | 0.714 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | xcopa | C09 | 0.698 | -0.016 |
| Qwen/Qwen2.5-1.5B-Instruct | xcopa | C10 | 0.714 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | xcopa | C11 | 0.734 | 0.02 |
| Qwen/Qwen2.5-1.5B-Instruct | xnli | C00 | 0.35 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | xnli | C09 | 0.356667 | 0.006667 |
| Qwen/Qwen2.5-1.5B-Instruct | xnli | C10 | 0.35 | 0.0 |
| Qwen/Qwen2.5-1.5B-Instruct | xnli | C11 | 0.393333 | 0.043333 |
| Qwen/Qwen2.5-7B-Instruct | belebele | C00 | 0.773333 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | belebele | C09 | 0.786667 | 0.013333 |
| Qwen/Qwen2.5-7B-Instruct | belebele | C10 | 0.773333 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | belebele | C11 | 0.82 | 0.046667 |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | C00 | 0.520354 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | C09 | 0.507965 | -0.012389 |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | C10 | 0.307965 | -0.212389 |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | C11 | 0.486726 | -0.033628 |
| Qwen/Qwen2.5-7B-Instruct | wisesight | C00 | 0.45 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | wisesight | C09 | 0.443333 | -0.006667 |
| Qwen/Qwen2.5-7B-Instruct | wisesight | C10 | 0.45 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | wisesight | C11 | 0.456667 | 0.006667 |
| Qwen/Qwen2.5-7B-Instruct | xcopa | C00 | 0.836 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | xcopa | C09 | 0.838 | 0.002 |
| Qwen/Qwen2.5-7B-Instruct | xcopa | C10 | 0.836 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | xcopa | C11 | 0.824 | -0.012 |
| Qwen/Qwen2.5-7B-Instruct | xnli | C00 | 0.513333 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | xnli | C09 | 0.533333 | 0.02 |
| Qwen/Qwen2.5-7B-Instruct | xnli | C10 | 0.513333 | 0.0 |
| Qwen/Qwen2.5-7B-Instruct | xnli | C11 | 0.506667 | -0.006667 |
| meta-llama/Llama-3.1-8B-Instruct | belebele | C00 | 0.65 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | belebele | C09 | 0.696667 | 0.046667 |
| meta-llama/Llama-3.1-8B-Instruct | belebele | C10 | 0.636667 | -0.013333 |
| meta-llama/Llama-3.1-8B-Instruct | belebele | C11 | 0.673333 | 0.023333 |
| meta-llama/Llama-3.1-8B-Instruct | thai_exam | C00 | 0.341593 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | thai_exam | C09 | 0.366372 | 0.024779 |
| meta-llama/Llama-3.1-8B-Instruct | thai_exam | C10 | 0.051327 | -0.290265 |
| meta-llama/Llama-3.1-8B-Instruct | thai_exam | C11 | 0.336283 | -0.00531 |
| meta-llama/Llama-3.1-8B-Instruct | wisesight | C00 | 0.413333 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | wisesight | C09 | 0.396667 | -0.016667 |
| meta-llama/Llama-3.1-8B-Instruct | wisesight | C10 | 0.413333 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | wisesight | C11 | 0.396667 | -0.016667 |
| meta-llama/Llama-3.1-8B-Instruct | xcopa | C00 | 0.742 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | xcopa | C09 | 0.75 | 0.008 |
| meta-llama/Llama-3.1-8B-Instruct | xcopa | C10 | 0.742 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | xcopa | C11 | 0.744 | 0.002 |
| meta-llama/Llama-3.1-8B-Instruct | xnli | C00 | 0.383333 | 0.0 |
| meta-llama/Llama-3.1-8B-Instruct | xnli | C09 | 0.38 | -0.003333 |
| meta-llama/Llama-3.1-8B-Instruct | xnli | C10 | 0.376667 | -0.006667 |
| meta-llama/Llama-3.1-8B-Instruct | xnli | C11 | 0.35 | -0.033333 |
| openthaigpt/openthaigpt1.5-7b-instruct | belebele | C00 | 0.76 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | belebele | C09 | 0.776667 | 0.016667 |
| openthaigpt/openthaigpt1.5-7b-instruct | belebele | C10 | 0.753333 | -0.006667 |
| openthaigpt/openthaigpt1.5-7b-instruct | belebele | C11 | 0.8 | 0.04 |
| openthaigpt/openthaigpt1.5-7b-instruct | thai_exam | C00 | 0.522124 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | thai_exam | C09 | 0.527434 | 0.00531 |
| openthaigpt/openthaigpt1.5-7b-instruct | thai_exam | C10 | 0.350442 | -0.171681 |
| openthaigpt/openthaigpt1.5-7b-instruct | thai_exam | C11 | 0.509735 | -0.012389 |
| openthaigpt/openthaigpt1.5-7b-instruct | wisesight | C00 | 0.45 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | wisesight | C09 | 0.42 | -0.03 |
| openthaigpt/openthaigpt1.5-7b-instruct | wisesight | C10 | 0.45 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | wisesight | C11 | 0.433333 | -0.016667 |
| openthaigpt/openthaigpt1.5-7b-instruct | xcopa | C00 | 0.846 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | xcopa | C09 | 0.854 | 0.008 |
| openthaigpt/openthaigpt1.5-7b-instruct | xcopa | C10 | 0.846 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | xcopa | C11 | 0.838 | -0.008 |
| openthaigpt/openthaigpt1.5-7b-instruct | xnli | C00 | 0.513333 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | xnli | C09 | 0.516667 | 0.003333 |
| openthaigpt/openthaigpt1.5-7b-instruct | xnli | C10 | 0.513333 | 0.0 |
| openthaigpt/openthaigpt1.5-7b-instruct | xnli | C11 | 0.486667 | -0.026667 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | belebele | C00 | 0.696667 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | belebele | C09 | 0.686667 | -0.01 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | belebele | C10 | 0.696667 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | belebele | C11 | 0.706667 | 0.01 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | C00 | 0.415929 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | C09 | 0.40708 | -0.00885 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | C10 | 0.364602 | -0.051327 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | C11 | 0.39823 | -0.017699 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | wisesight | C00 | 0.44 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | wisesight | C09 | 0.433333 | -0.006667 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | wisesight | C10 | 0.443333 | 0.003333 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | wisesight | C11 | 0.44 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xcopa | C00 | 0.788 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xcopa | C09 | 0.794 | 0.006 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xcopa | C10 | 0.788 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xcopa | C11 | 0.822 | 0.034 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xnli | C00 | 0.42 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xnli | C09 | 0.396667 | -0.023333 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xnli | C10 | 0.42 | 0.0 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xnli | C11 | 0.393333 | -0.026667 |

## Extraction effect (how much is lost to the parser)

| model | benchmark | strict C00 | thai_aware C06 | lenient C07 | thai_aware_gain | extraction_gain |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-1.5B-Instruct | belebele | 0.6467 | 0.6467 | 0.6467 | 0.0000 | 0.0000 |
| Qwen/Qwen2.5-1.5B-Instruct | thai_exam | 0.3558 | 0.3575 | 0.3575 | 0.0018 | 0.0018 |
| Qwen/Qwen2.5-1.5B-Instruct | wisesight | 0.3333 | 0.3333 | 0.3333 | -0.0000 | -0.0000 |
| Qwen/Qwen2.5-1.5B-Instruct | xcopa | 0.7140 | 0.7160 | 0.7160 | 0.0020 | 0.0020 |
| Qwen/Qwen2.5-1.5B-Instruct | xnli | 0.3500 | 0.3500 | 0.3500 | 0.0000 | 0.0000 |
| Qwen/Qwen2.5-7B-Instruct | belebele | 0.7733 | 0.7733 | 0.7733 | -0.0000 | -0.0000 |
| Qwen/Qwen2.5-7B-Instruct | thai_exam | 0.5204 | 0.5186 | 0.5186 | -0.0018 | -0.0018 |
| Qwen/Qwen2.5-7B-Instruct | wisesight | 0.4500 | 0.4500 | 0.4500 | 0.0000 | 0.0000 |
| Qwen/Qwen2.5-7B-Instruct | xcopa | 0.8360 | 0.8380 | 0.8380 | 0.0020 | 0.0020 |
| Qwen/Qwen2.5-7B-Instruct | xnli | 0.5133 | 0.5133 | 0.5133 | -0.0000 | -0.0000 |
| meta-llama/Llama-3.1-8B-Instruct | belebele | 0.6500 | 0.6500 | 0.6500 | 0.0000 | 0.0000 |
| meta-llama/Llama-3.1-8B-Instruct | thai_exam | 0.3416 | 0.3416 | 0.3434 | 0.0000 | 0.0018 |
| meta-llama/Llama-3.1-8B-Instruct | wisesight | 0.4133 | 0.4133 | 0.4133 | -0.0000 | -0.0000 |
| meta-llama/Llama-3.1-8B-Instruct | xcopa | 0.7420 | 0.7420 | 0.7420 | 0.0000 | 0.0000 |
| meta-llama/Llama-3.1-8B-Instruct | xnli | 0.3833 | 0.3867 | 0.3867 | 0.0033 | 0.0033 |
| openthaigpt/openthaigpt1.5-7b-instruct | belebele | 0.7600 | 0.7600 | 0.7600 | 0.0000 | 0.0000 |
| openthaigpt/openthaigpt1.5-7b-instruct | thai_exam | 0.5221 | 0.5221 | 0.5221 | 0.0000 | 0.0000 |
| openthaigpt/openthaigpt1.5-7b-instruct | wisesight | 0.4500 | 0.4467 | 0.4467 | -0.0033 | -0.0033 |
| openthaigpt/openthaigpt1.5-7b-instruct | xcopa | 0.8460 | 0.8440 | 0.8440 | -0.0020 | -0.0020 |
| openthaigpt/openthaigpt1.5-7b-instruct | xnli | 0.5133 | 0.5100 | 0.5100 | -0.0033 | -0.0033 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | belebele | 0.6967 | 0.6967 | 0.6967 | 0.0000 | 0.0000 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | thai_exam | 0.4159 | 0.4159 | 0.4159 | -0.0000 | -0.0000 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | wisesight | 0.4400 | 0.4400 | 0.4400 | 0.0000 | 0.0000 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xcopa | 0.7880 | 0.7880 | 0.7880 | 0.0000 | 0.0000 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | xnli | 0.4200 | 0.4200 | 0.4200 | 0.0000 | 0.0000 |

## Ranking stability

* Kendall tau (mean ordering) mean across config pairs: **0.715**, min: **0.0**

| model | best rank | worst rank | range | n rankings |
| --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-1.5B-Instruct | 1 | 5 | 4 | 80 |
| Qwen/Qwen2.5-7B-Instruct | 1 | 3 | 2 | 80 |
| meta-llama/Llama-3.1-8B-Instruct | 1 | 5 | 4 | 80 |
| openthaigpt/openthaigpt1.5-7b-instruct | 1 | 5 | 4 | 80 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 1 | 5 | 4 | 80 |

## Variance decomposition

Design: `accuracy ~ model + benchmark + config + model:benchmark (balanced ANOVA)` · n_cells=400 · R²=0.871423

| term | df | SS | partial η² | share of total SS |
| --- | --- | --- | --- | --- |
| model | 4 | 1.4258 | 0.4723 | 0.1151 |
| benchmark | 4 | 8.0331 | 0.8345 | 0.6483 |
| config | 15 | 1.1065 | 0.4099 | 0.0893 |
| model_x_benchmark | 16 | 0.2318 | 0.1270 | 0.0187 |
| residual | 360 | 1.5931 | – | 0.1286 |

## Variance floor

# Variance floor — Thai-orthography configs

Range of accuracy movement induced by the primary Thai-orthography configs
(C01–C08, C12–C15) on each benchmark, in points of accuracy.

## belebele

* worst-case range across models (delta_range × 100): **45.0 points** (model `typhoon-ai/llama3.1-typhoon2-8b-instruct`)
* mean range across models: 31.87 points
* smallest gap between two models larger than that range: **none**
* gaps under 45.0 points are inside harness noise on this benchmark.

| model | delta_range (pts) | argmin | argmax | acc_min | acc_max |
|---|---|---|---|---|---|
| Qwen/Qwen2.5-1.5B-Instruct | 37.33 | C08 | C04 | 0.273333 | 0.646667 |
| Qwen/Qwen2.5-7B-Instruct | 7.67 | C02 | C05 | 0.7 | 0.776667 |
| meta-llama/Llama-3.1-8B-Instruct | 30.67 | C15 | C04 | 0.343333 | 0.65 |
| openthaigpt/openthaigpt1.5-7b-instruct | 38.67 | C02 | C03 | 0.38 | 0.766667 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 45.0 | C02 | C05 | 0.253333 | 0.703333 |

## thai_exam

* worst-case range across models (delta_range × 100): **28.85 points** (model `typhoon-ai/llama3.1-typhoon2-8b-instruct`)
* mean range across models: 19.43 points
* smallest gap between two models larger than that range: **none**
* gaps under 28.85 points are inside harness noise on this benchmark.

| model | delta_range (pts) | argmin | argmax | acc_min | acc_max |
|---|---|---|---|---|---|
| Qwen/Qwen2.5-1.5B-Instruct | 21.24 | C08 | C04 | 0.152212 | 0.364602 |
| Qwen/Qwen2.5-7B-Instruct | 9.73 | C02 | C08 | 0.428319 | 0.525664 |
| meta-llama/Llama-3.1-8B-Instruct | 17.52 | C02 | C14 | 0.219469 | 0.39469 |
| openthaigpt/openthaigpt1.5-7b-instruct | 19.82 | C02 | C04 | 0.323894 | 0.522124 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 28.85 | C15 | C04 | 0.129204 | 0.417699 |

## wisesight

* worst-case range across models (delta_range × 100): **34.67 points** (model `meta-llama/Llama-3.1-8B-Instruct`)
* mean range across models: 16.2 points
* smallest gap between two models larger than that range: **none**
* gaps under 34.67 points are inside harness noise on this benchmark.

| model | delta_range (pts) | argmin | argmax | acc_min | acc_max |
|---|---|---|---|---|---|
| Qwen/Qwen2.5-1.5B-Instruct | 7.33 | C08 | C05 | 0.263333 | 0.336667 |
| Qwen/Qwen2.5-7B-Instruct | 4.33 | C14 | C01 | 0.436667 | 0.48 |
| meta-llama/Llama-3.1-8B-Instruct | 34.67 | C02 | C01 | 0.166667 | 0.513333 |
| openthaigpt/openthaigpt1.5-7b-instruct | 7.67 | C08 | C13 | 0.393333 | 0.47 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 27.0 | C02 | C14 | 0.286667 | 0.556667 |

## xcopa

* worst-case range across models (delta_range × 100): **56.6 points** (model `openthaigpt/openthaigpt1.5-7b-instruct`)
* mean range across models: 26.68 points
* smallest gap between two models larger than that range: **none**
* gaps under 56.6 points are inside harness noise on this benchmark.

| model | delta_range (pts) | argmin | argmax | acc_min | acc_max |
|---|---|---|---|---|---|
| Qwen/Qwen2.5-1.5B-Instruct | 24.0 | C08 | C04 | 0.476 | 0.716 |
| Qwen/Qwen2.5-7B-Instruct | 21.4 | C02 | C04 | 0.626 | 0.84 |
| meta-llama/Llama-3.1-8B-Instruct | 17.0 | C15 | C04 | 0.572 | 0.742 |
| openthaigpt/openthaigpt1.5-7b-instruct | 56.6 | C15 | C04 | 0.28 | 0.846 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 14.4 | C14 | C04 | 0.644 | 0.788 |

## xnli

* worst-case range across models (delta_range × 100): **32.33 points** (model `typhoon-ai/llama3.1-typhoon2-8b-instruct`)
* mean range across models: 19.0 points
* smallest gap between two models larger than that range: **none**
* gaps under 32.33 points are inside harness noise on this benchmark.

| model | delta_range (pts) | argmin | argmax | acc_min | acc_max |
|---|---|---|---|---|---|
| Qwen/Qwen2.5-1.5B-Instruct | 31.33 | C08 | C03 | 0.106667 | 0.42 |
| Qwen/Qwen2.5-7B-Instruct | 10.67 | C15 | C08 | 0.466667 | 0.573333 |
| meta-llama/Llama-3.1-8B-Instruct | 9.0 | C15 | C01 | 0.333333 | 0.423333 |
| openthaigpt/openthaigpt1.5-7b-instruct | 11.67 | C15 | C08 | 0.426667 | 0.543333 |
| typhoon-ai/llama3.1-typhoon2-8b-instruct | 32.33 | C02 | C03 | 0.15 | 0.473333 |


## ThaiEval reporting checklist

1. **Prompt language** — instruction/answer-format language (th/en).
2. **Shots** — 0-shot or k-shot, and which split the shots came from.
3. **Option-symbol set** — `A/B/C/D`, `ก/ข/ค/ง`, `๑/๒/๓/๔`, `1/2/3/4`.
4. **Extraction rule** — strict / Thai-aware / lenient, and the parse rate.
5. **Decoding** — temperature, top_p, seed, dtype, max_new_tokens.
6. **Max tokens** — the output token cap (32 generate vs 768 thinking).

## Determinism check

`Qwen/Qwen2.5-1.5B-Instruct` · C00 · thai_exam · n=565 · cached=0.35575221238938054 · rerun=0.35398230088495575 · **determinism_delta=-0.0017699115044247926**

## Extraction stress set (human verification)

* worksheet rows: 9350 · human-verified: 9350 (100.0 %) · `verified_by: human:native-speaker`

| block | rows | verify y | verify n | single | multi | blank |
| --- | --- | --- | --- | --- | --- | --- |
| parsed anchors | 20 | 20 | 0 | 0 | 0 | 0 |
| unparsed census | 9330 | 1 | 9329 | 7469 | 589 | 1271 |

* strict-parser misses among the unparsed rows: 8058 / 9330 (86.4 %) name a valid option (single 7469 · multi 589); 1271 name no valid option.

* extractor reading right on the parsed anchors: 20 / 20.

## Verified rescoring (v0.2 — human-verified readings folded in)

Human readings from the verified stress set replace the strict parser on unparsed rows (`verified_single`: a single-option reading equal to the gold index counts correct; multi and blank stay wrong). `verified_scores.csv` has the per-cell numbers; strict accuracy is regression-guarded against `scores.csv`.

| label | n | unparsed | single | multi | blank | single correct | strict acc | verified-single acc | multi-gold acc | gain pts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| belebele | 24000 | 1701 | 1465 | 200 | 36 | 1041 | 0.645167 | 0.688542 | 0.694458 | 4.34 |
| thai_exam | 45200 | 4243 | 2906 | 386 | 951 | 1253 | 0.388031 | 0.415752 | 0.422279 | 2.77 |
| wisesight | 24000 | 928 | 864 | 1 | 63 | 412 | 0.408375 | 0.425542 | 0.425583 | 1.72 |
| xcopa | 40000 | 1449 | 1312 | 2 | 135 | 1014 | 0.7338 | 0.75915 | 0.7592 | 2.53 |
| xnli | 24000 | 1009 | 922 | 0 | 87 | 366 | 0.424292 | 0.439542 | 0.439542 | 1.52 |
| ALL | 157200 | 9330 | 7469 | 589 | 1272 | 4086 | 0.523912 | 0.549905 | 0.552704 | 2.6 |

Variance floor, before → after (worst-model range across the primary Thai-orthography configs, points):

| benchmark | strict range | verified range | smallest gap > range (verified) |
| --- | --- | --- | --- |
| belebele | 45.0000 | 12.3300 | – |
| thai_exam | 28.8500 | 7.4300 | 9.3800 |
| wisesight | 34.6700 | 14.3300 | – |
| xcopa | 56.6000 | 14.4000 | – |
| xnli | 32.3300 | 12.3300 | – |

* Ranking stability (Kendall tau across config pairs): mean 0.715 → 0.925, min 0.0 → 0.6.
* Variance decomposition: config partial η² 0.409873 → 0.095159, model 0.472296 → 0.724612, R² 0.871423 → 0.952373.

