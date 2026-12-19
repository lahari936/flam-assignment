# Lab notebook

Single session, 2026-12-19, in order. Written with Claude Code (see `AI_USAGE.md`).

1. **Read the starter kit.** Hypotheses: per-word denominator is the conceptual flaw; `lower()`, `split(" ")`,
   mean of ratios are code issues; NFC or the seed is the decoy.
2. **Data.** Chose FLORES-200 dev+devtest, 8 languages, because it is line-aligned. Downloaded the tarball and
   five tokenizers.
3. **Audit, first run.** Reproduced 1.265 / 7.448 exactly. Lowercasing moved English only (-3.45% on FLORES).
4. **Dead end.** The run crashed printing the sample pairs: `UnicodeEncodeError` (cp1252). Passing
   `PYTHONIOENCODING` did not help because `python -E` ignores it. Fixed with `sys.stdout.reconfigure`.
5. **Surprise.** The "parallel" sample files are not translations of each other (line 1: airport traffic vs
   morning tea). Every cross-language sample number is void.
6. **Surprise.** I did not know which way the per-sentence correction would go. On the sample it lowers the ratio
   (6.11 → 4.78), on FLORES it raises it (6.34 → 7.44). The toy corpus gave the wrong direction.
7. **Revision.** `split(" ")` moves the sample by 1-2%; on FLORES it moves the ratio by 0.001. Classed as minor.
8. **Weak experiment caught.** NFC check on FLORES showed 0 changes, but the prep script had already normalised.
   Re-ran on NFD copies: 1.2–4.0% more tokens without NFC. NFC is right.
9. **Five tokenizers.** Hindi ratio ranges 1.25 to 7.44 on identical text. The report's "property of the script"
   claim is wrong. Qwen2.5 (4.43) is far from o200k (1.57), so vocabulary size alone does not predict it.
10. **KV arithmetic.** 25.7 sequences. Tried GiB as an alternative (29.2); rejected because batch 32 preempts 7.
11. **Log.** `reported_tok_s` = (prompt + gen) × requests / wall on every row. Goodput at bs 24 is 201.
12. **Surprise, unresolved.** p95 end-to-end latency exceeds the run's wall clock in 12 of 13 rows. I cannot
    explain it from the log; flagged instead of explained. Also 11.6 s of the bs-24 wall clock is not covered
    by TTFT + decode.
13. **Part C.** Compared the paths by arithmetic: compute is cheap; reviewer time and four unreviewable
    languages the real limits, so try prompting first with a dated switch to SFT.

**Not done:** no live serving run (no L4), so the B2 change is a prediction. No per-language quality evaluation.
No code-mixed or romanised text.
