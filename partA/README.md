# Part A: tokenizer audit

## A1. Corpus

FLORES-200 `dev` + `devtest` ([source tarball](https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz), CC BY-SA 4.0, NLLB Team).
SHA-256 of the tarball: `b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`.

- 8 languages: English, Hindi, Marathi, Bengali, Kannada, Tamil, Telugu, Malayalam (four Dravidian).
- 2009 line-aligned sentences per language (997 dev + 1012 devtest).
- Domain: sentences from English Wikimedia sources (news, how-to, travel), translated by professionals.
- Preprocessing: strip, NFC. No lowercasing, no filtering. Rebuild with `python partA/prepare_corpus.py <extracted dir>`.

**What this corpus cannot tell you.** It is edited, formal, translated prose. It has no chat, no code-mixing,
no romanised Hindi or Kannada, no code, no digits-heavy business text. Translations follow English sentence
structure and may be longer than native writing. The confidence intervals cover sampling of these sentences
only, not the gap between this domain and production traffic. It says nothing about model quality per language.

## A2. Audit of `fertility.py`

Command for every row: `python partA/audit.py` (output: [results/audit.txt](results/audit.txt)).
"sample" is the intern's toy corpus, "FLORES" is 2009 sentences. Ratio = Hindi / English, gpt2.
Experiment 0 reproduces the report: 1.265 / 7.448, ratio 5.887.

### Flaws

| # | flaw | before → after (sample) | before → after (FLORES) | what the delta shows |
|---|---|---|---|---|
| F1 | **Conceptual: per-word denominator.** A word does not carry the same content across languages. | ratio per word 6.11 → per sentence 4.78 | 6.34 → 7.44 | Hindi uses 1.17 words per English word on FLORES, so per-word understates cost there by 15%. |
| F2 | **Sample corpus is not parallel** (experiment 5). | line 1: "Bengaluru airport…" vs "I like morning tea" | n/a | No cross-language cost claim can come from these files; F1's sample figure is meaningless for this reason. |
| F3 | **One tokenizer, and the report blames the script** (experiment 6). | n/a | 7.44 (gpt2) → 1.57 (o200k), 1.25 (XLM-R) | Same text, ratio changes 6×, so it is mostly a tokenizer property. |
| F4 | **"tok/char confirms it"** is not independent: same token counts, another denominator (experiment 9). | n/a | per codepoint 7.45, per byte 2.90, per grapheme 11.36 | The answer depends on the unit, so agreement of two units proves nothing. |
| F5 | Code bug: `lower()` changes English input only. | 5.887 → 6.059 | 6.105 → 6.323 | English fertility was inflated 3.5%, ratio understated 3.4%. Production text is not lowercased. |
| F6 | Code bug: `split(" ")` counts empty strings as words. | eng 1.265 → 1.283, hin 7.448 → 7.598 | ratio 6.105 → 6.106 | Lowers fertility 1–2% on the sample (double spaces), negligible on clean text. |
| F7 | Mean of per-line ratios instead of ratio of totals. | 5.887 → 5.908 | 6.105 → 6.120 | Short lines get equal weight with long ones. Under 1%. |

F5–F7 are real but small. F1–F4 are what would change the decision.

### Looks suspicious, is fine

- **NFC normalisation** (experiment 7). On NFC input it changes 0 lines and 0 tokens. On NFD copies of the same
  text it removes a 1.2–4.0% token inflation. It is correct.
- **`random.seed(1337)`** (experiment 8). Nothing random is used. Dead code, no effect on output.

## A3. Corrected analysis

`python partA/analyze.py` (full table with five tokenizers and four denominators:
[results/comparison.txt](results/comparison.txt), [csv](results/comparison.csv)).

Tokens for the same content, relative to English (`x_eng`):

| lang | gpt2 | cl100k | o200k | XLM-R | Qwen2.5 |
|---|---|---|---|---|---|
| hin | 7.44 | 4.78 | 1.57 | 1.25 | 4.43 |
| mar | 7.83 | 5.04 | 1.82 | 1.22 | 4.61 |
| ben | 9.63 | 5.90 | 1.72 | 1.38 | 5.04 |
| kan | 13.59 | 8.87 | 1.98 | 1.36 | 6.93 |
| tam | 15.48 | 7.63 | 1.98 | 1.35 | 6.11 |
| tel | 13.00 | 8.32 | 1.94 | 1.33 | 7.02 |
| mal | 15.15 | 8.94 | 1.95 | 1.37 | 7.23 |

**The number that should drive routing and cost: total tokens for parallel content, language ÷ English,
measured with the tokenizer of the model that will serve it.** The denominator must hold constant what the user
asked for and received. Parallel sentences hold meaning constant. Words, codepoints, graphemes and bytes all
encode writing-system and morphology differences, so they move for reasons unrelated to the bill.
It is a token ratio, not a price ratio: price per token differs between models.
