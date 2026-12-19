# Casual tone in six Indic languages

**Recommendation: (c) prompt engineering for the launch, with (a) a LoRA SFT pass as a pre-decided fallback for any
language that misses the bar on day 7.** Not (b): a ≤1B rewriter adds a second model to latency and cost and can
silently change facts.

## Assumptions
- The main model is about 4B, we can fine-tune it, and it can follow a style instruction in these languages.
- "Casual" means spoken register, including normal English code-mixing. Product must confirm with 10 examples.
- Speeds below are estimates, not measurements.

## Back-of-envelope arithmetic
- **Reviewer:** 10 h/week × 3 = 30 h. A blind pairwise judgement at 45 s gives 80/h. One evaluation round
  (100 prompts × Hindi, Kannada) = 2.5 h.
- **Prompt path:** 6 languages × 3 prompt variants × 100 prompts × 300 output tokens = 0.54M tokens, under
  1 GPU-hour. Serving cost: about 200 extra prompt tokens per request. Prefix caching would remove
  most of that compute if the engine supports it.
- **SFT fallback:** 6 × 5,000 = 30k pairs, 9M generated tokens, about 2 h at an assumed 1,500 tok/s.
  Training: 30k × 600 tokens × 3 epochs = 54M tokens, about 5 h at 3,000 tok/s. Reviewing 3% of the Hindi and Kannada
  data (300 pairs at 60 s) = 5 h. Compute is not the limit; reviewing is.
- **Rewriter (b):** 300 tokens at an assumed 150 tok/s per stream = +2 s per reply.

## Success metric
On 100 held-out prompts per language, the native reviewer prefers the new reply over today's, blind, in **≥70%**
of Hindi and of Kannada cases (lower 95% bound about 61%), and factual errors rise by no more than 2 points.

## The four languages nobody can review
Tamil, Telugu, Bengali and Marathi cannot be certified with these constraints. An LLM judge is used only if it
agrees with the reviewer on ≥80% of Hindi and Kannada pairs, and even then it is unvalidated for the other four.
Ship them behind a flag and tell launch review this, or get about 3 h of a native speaker for each.

## Kill criterion
- **Day 7:** prompt-only below 65% preference in Hindi or Kannada → start SFT for that language.
- **Day 17:** SFT below 70%, or factual errors up more than 2 points → drop it, launch the best prompt, report the gap.

## Day 1 experiment
Run the current prompt and three variants (plain instruction; instruction plus 5 native-written casual examples;
the same with a code-mixing rule) on 50 Hindi and 50 Kannada real user prompts. The reviewer ranks them blind
(about 2.5 h). This tells us whether the model can produce the register at all. If even the best examples-based
variant fails, do not wait for day 7: start SFT data work.
