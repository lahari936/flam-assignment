# Memo: Indic serving cost

**Do not budget "6× for Hindi".** The 6× is a gpt2 artefact measured on files that are not parallel.

**Corrected headline** (FLORES-200, 2009 parallel sentences, tokens relative to English):

| tokenizer | Hindi | Kannada | Tamil | Telugu |
|---|---|---|---|---|
| o200k | 1.57 | 1.98 | 1.98 | 1.94 |
| Qwen2.5 | 4.43 | 6.93 | 6.11 | 7.02 |
| gpt2 (report's) | 7.44 | 13.59 | 15.48 | 13.00 |

95% sampling intervals are within ±1% of each value.

**Recommendation**
1. Before any routing decision, run `analyze.py --tokenizer hf:<our serving model>`. Our spec says 128k vocab
   but does not name the tokenizer, and the answer ranges from 1.2× to 7× with that choice.
2. Do not route Indic traffic elsewhere just because of script. Route on measured cost = token ratio × price per
   token, and only to models that pass a per-language quality evaluation, which this work did not do.
3. Plan capacity per language. A single "Indic" multiplier hides Kannada/Tamil/Telugu costing more than Hindi.
4. XLM-R's low ratios (1.22–1.38) show what an Indic-aware vocabulary can reach. It is an encoder and cannot
   serve replies.

**Biggest caveat.** FLORES is formal translated prose. Real users code-mix and write in Latin script, which can
change these ratios in either direction.

**Production metric.** Tokens per grapheme cluster, per language, on live prompts and completions. Compare with the
FLORES value for the serving tokenizer (for o200k: Hindi 0.49, Kannada 0.59). Alert on more than 15% drift. It is
only a drift check within one language, never a cross-language cost measure.
