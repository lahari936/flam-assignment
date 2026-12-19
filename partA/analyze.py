"""Corrected cross-language tokenizer comparison.

All ratios are corpus totals (sum of tokens / sum of units), never means of per-line ratios.
`x_eng` is the routing number: tokens for the same sentences, relative to English.

Usage: python partA/analyze.py [--tokenizer NAME ...] [--corpus LANG=PATH ...]
NAME is a tiktoken encoding, or hf:<repo_id>.
"""
import argparse
import csv
import random
import sys
from pathlib import Path

import regex

HERE = Path(__file__).parent
LANGS = ["eng", "hin", "mar", "ben", "kan", "tam", "tel", "mal"]
TOKENIZERS = ["gpt2", "cl100k_base", "o200k_base", "hf:xlm-roberta-base", "hf:Qwen/Qwen2.5-0.5B"]


def load_tokenizer(spec):
    if spec.startswith("hf:"):
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(spec[3:])
        return lambda s: tok.encode(s, add_special_tokens=False)
    import tiktoken
    enc = tiktoken.get_encoding(spec)
    return lambda s: enc.encode(s, disallowed_special=())  # treat "<|...|>" in input as text


def read_lines(path):
    text = Path(path).read_text(encoding="utf-8")
    return [s.strip() for s in text.split("\n") if s.strip()]


def units(line):
    return {"words": len(line.split()), "graphemes": len(regex.findall(r"\X", line)),
            "codepoints": len(line), "bytes": len(line.encode("utf-8"))}


def measure(lines, encode):
    tokens = [len(encode(s)) for s in lines]
    total = {k: sum(units(s)[k] for s in lines) for k in units("")}
    return tokens, total


def bootstrap_ci(a, b, n=1000, seed=0):
    """95% CI of sum(a)/sum(b), resampling sentence pairs."""
    rng = random.Random(seed)
    idx = range(len(a))
    ratios = []
    for _ in range(n):
        s = rng.choices(idx, k=len(a))
        ratios.append(sum(a[i] for i in s) / sum(b[i] for i in s))
    ratios.sort()
    return ratios[int(.025 * n)], ratios[int(.975 * n)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tokenizer", action="append")
    ap.add_argument("--corpus", action="append", metavar="LANG=PATH",
                    help="first one is the baseline; must be line-parallel")
    args = ap.parse_args()
    corpus = dict(c.split("=", 1) for c in args.corpus) if args.corpus else \
        {lang: HERE / "corpus" / f"{lang}.txt" for lang in LANGS}
    data = {lang: read_lines(p) for lang, p in corpus.items()}
    base = next(iter(data))
    if len({len(v) for v in data.values()}) != 1:
        raise SystemExit("corpora are not parallel: " + str({k: len(v) for k, v in data.items()}))

    rows = []
    for name in args.tokenizer or TOKENIZERS:
        encode = load_tokenizer(name)
        res = {lang: measure(lines, encode) for lang, lines in data.items()}
        print(f"\n{name}  (n={len(data[base])} sentences)")
        print(f"{'lang':<6}{'tok/sent':>9}{'tok/word':>10}{'tok/graph':>10}{'tok/cp':>8}"
              f"{'tok/byte':>10}{'x_' + base:>8}  95% CI")
        for lang, (tok, tot) in res.items():
            t = sum(tok)
            x = t / sum(res[base][0])
            lo, hi = bootstrap_ci(tok, res[base][0])
            row = {"tokenizer": name, "lang": lang, "tok_per_sentence": t / len(tok),
                   "tok_per_word": t / tot["words"], "tok_per_grapheme": t / tot["graphemes"],
                   "tok_per_codepoint": t / tot["codepoints"], "tok_per_byte": t / tot["bytes"],
                   "x_base": x, "ci_lo": lo, "ci_hi": hi}
            rows.append(row)
            print(f"{lang:<6}{row['tok_per_sentence']:>9.2f}{row['tok_per_word']:>10.2f}"
                  f"{row['tok_per_grapheme']:>10.3f}{row['tok_per_codepoint']:>8.3f}"
                  f"{row['tok_per_byte']:>10.3f}{x:>8.2f}  [{lo:.2f}, {hi:.2f}]")
    if not args.corpus and not args.tokenizer:
        (HERE / "results").mkdir(exist_ok=True)
        with open(HERE / "results" / "comparison.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=rows[0])
            w.writeheader()
            w.writerows({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in rows)


if __name__ == "__main__":
    main()
