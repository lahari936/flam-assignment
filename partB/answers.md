# Part B: capacity reconciliation

Every number: `python partB/calc.py` (output: [calc_output.txt](calc_output.txt)).

## B1. KV cache

(a) Keys and values × layers × KV heads × head_dim × bytes = 2 × 28 × 8 × 128 × 2 = **114,688 bytes/token** (112 KiB).
GQA: the 8 KV heads count, not the 24 query heads.

(b)
- Usable: 24 GB × 0.92 = 22.08 GB
- Minus weights 4.2e9 × 2 B = 8.40 GB, minus overhead 1.60 GB → **12.08 GB** for KV
- One 4096-token sequence: 4096 × 114,688 = 0.4698 GB
- 12.08 / 0.4698 = 25.7 → **about 25 sequences**

Check: predicted utilisation at batch 24 is 24 × 0.4698 / 12.08 = 0.93, the log says 0.93. Batch 32 preempts
7 = 32 − 25, batch 48 preempts 23 = 48 − 25.
Reading "24 GB" as GiB gives 29.2 sequences; that would predict about 3 preemptions at batch 32, not 7, so it is rejected.

## B2. The anomaly

Prompt 3584, `reported_tok_s`: 1311 (bs 16) → 1607 (bs 24) → **1384 (bs 32) → 1299 (bs 48)**. Throughput falls
as batch grows. In the same rows `kv_cache_util` reaches 0.97, `preempted_seqs` goes 0 → 7 → 23 and
`wall_clock_s` jumps 61 → 95 → 151.

Mechanism: the KV cache holds about 25 full sequences. Extra requests are admitted, run out of blocks as they
grow, get preempted, and finish later in a smaller, less efficient second wave, repeating work if the scheduler
recomputes. The log does not say whether it recomputes or swaps.

**Change:** cap concurrency at 24 (`max_num_seqs=24` in vLLM). Predicted for 48 requests: two waves of the
bs-24 row = 122 s instead of 151 s (−19%), goodput 162 → 201 tok/s (+24%), preemptions 23 → 0.
Cost: the second wave waits about 61 s for its first token, so TTFT for queued requests gets much worse.
This is a prediction, not a measurement. An fp8 KV cache (about 51 sequences) is the alternative to test if
queueing is unacceptable.

## B3. The misread column

`reported_tok_s` counts **prompt + generated** tokens: batch × (prompt + gen) / wall reproduces it on all 13 rows
(`recount` column). So longer prompts inflate it without producing more output.

Goodput of the bs-24 long row:
1. From wall clock: 24 × 512 / 61.16 = **200.9 output tok/s** (equals 1607.4 × 512 / 4096, same data).
2. From latency columns, independent of wall clock: 24 / 0.09607 s = **249.8 tok/s** while decoding.

The second is higher because it excludes everything outside steady decode: 11.6 s of the wall clock is not
explained by p50 TTFT + 511 × p50 ITL. The end-to-end figure to plan with is about 201.

What the report should have said:
- At batch 16, **short** prompts give more output: 294 tok/s vs 164 tok/s long. (The rows also differ in
  `gen_len`, 256 vs 512, so this is not a controlled prompt-length test.)
- Batch 48 at long context gives 162 output tok/s (1299 reported), not ~3200. Past about 24 it gets worse.
- Plan about 200 output tok/s per L4 for 3584-in / 512-out traffic.

**Data problem in the log:** `e2e_ms_p95` exceeds `wall_clock_s` in 12 of 13 rows (bs 1: 12.9 s vs 10.94 s).
With simultaneous submission no request can take longer than the run. The harness timers need checking before
anyone quotes latency. The throughput conclusions above use wall clock, which agrees with `reported_tok_s`.

## B4. Confirming metric

Pull the scheduler's preemption counter (vLLM: `vllm:num_preemptions_total`), as a delta per run. I expect 0 for
long-prompt runs up to batch 24, at least 7 at batch 32 and at least 23 at batch 48 (the log counts sequences
preempted at least once, the counter counts events). With the cap it should stay 0 at 48 requests. If the counter
stays 0 while throughput falls, the KV explanation is wrong. The spec does not name the serving engine; vLLM is
inferred from the parameter names.
