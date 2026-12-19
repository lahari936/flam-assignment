"""One experiment per claim about original/fertility.py. Each toggles exactly one thing.

Usage: python partA/audit.py
"""
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE / "original")]
import fertility  # the script under audit
from analyze import load_tokenizer, read_lines, units

SETS = {"sample": {l: HERE / "original" / "corpus_sample" / f"{l}_sample.txt" for l in ("eng", "hin")},
        "flores": {l: HERE / "corpus" / f"{l}.txt" for l in ("eng", "hin")}}


def fert(lines, encode, lower=True, split=lambda s: s.split(" "), micro=False):
    pairs = [(len(encode(s.lower() if lower else s)), len(split(s))) for s in lines]
    if micro:
        return sum(t for t, _ in pairs) / sum(w for _, w in pairs)
    return sum(t / w for t, w in pairs) / len(pairs)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    encode = load_tokenizer("gpt2")
    # raw lines exactly as the original script sees them
    data = {n: {l: fertility.read_lines(p) for l, p in d.items()} for n, d in SETS.items()}

    print("0. Reproduce the original script (gpt2)")
    for n, d in data.items():
        r = {l: fertility.analyze(x, encode) for l, x in d.items()}
        print(f"   {n}: eng fert={r['eng'][0]:.3f} tok/char={r['eng'][1]:.3f} | hin fert={r['hin'][0]:.3f} "
              f"tok/char={r['hin'][1]:.3f} | ratio={r['hin'][0] / r['eng'][0]:.3f}")
        assert abs(r["eng"][0] - fert(d["eng"], encode)) < 1e-9  # harness matches original

    experiments = [("1. lowercase on -> off", dict(lower=False)),
                   ("2. split(' ') -> split()", dict(split=str.split)),
                   ("3. mean of ratios -> ratio of totals", dict(micro=True))]
    for title, change in experiments:
        print(title)
        for n, d in data.items():
            b = {l: fert(x, encode) for l, x in d.items()}
            a = {l: fert(x, encode, **change) for l, x in d.items()}
            print(f"   {n}: " + " | ".join(f"{l} {b[l]:.3f}->{a[l]:.3f} ({a[l] / b[l] - 1:+.2%})" for l in d)
                  + f" | ratio {b['hin'] / b['eng']:.3f}->{a['hin'] / a['eng']:.3f}")

    print("4. Denominator: per word -> per parallel sentence (only valid if parallel)")
    for n, d in data.items():
        t = {l: sum(len(encode(s)) for s in x) for l, x in d.items()}
        w = {l: sum(len(s.split()) for s in x) for l, x in d.items()}
        print(f"   {n}: tok/word ratio={(t['hin'] / w['hin']) / (t['eng'] / w['eng']):.3f}  "
              f"total-token ratio={t['hin'] / t['eng']:.3f}  word-count ratio hin/eng={w['hin'] / w['eng']:.3f}")

    print("5. 'Parallel' claim for the sample corpus")
    for i, (e, h) in enumerate(zip(data["sample"]["eng"], data["sample"]["hin"]), 1):
        print(f"   {i:>2}: {e}  ||  {h}")

    print("6. 'Property of the script, not the tokenizer': same text, other tokenizers")
    for name in ["gpt2", "cl100k_base", "o200k_base", "hf:xlm-roberta-base", "hf:Qwen/Qwen2.5-0.5B"]:
        enc = load_tokenizer(name)
        t = {l: sum(len(enc(s)) for s in x) for l, x in data["flores"].items()}
        print(f"   {name:<24} hin/eng total tokens = {t['hin'] / t['eng']:.2f}")

    print("7. Looks suspicious, is fine: NFC normalisation")
    for n, d in SETS.items():
        for l, p in d.items():
            raw = [s for s in read_lines(p)]
            changed = sum(unicodedata.normalize("NFC", s) != s for s in raw)
            nfc = sum(len(encode(unicodedata.normalize("NFC", s))) for s in raw)
            print(f"   {n}/{l}: lines changed by NFC={changed}, tokens {sum(len(encode(s)) for s in raw)} -> {nfc}")

    print("   NFD input of the same text (ben/tam/kan/mal vowel signs decompose), then NFC:")
    for l in ("ben", "tam", "kan", "mal"):
        x = read_lines(HERE / "corpus" / f"{l}.txt")
        nfd = [unicodedata.normalize("NFD", s) for s in x]
        c = [sum(len(encode(s)) for s in v) for v in (x, nfd, [unicodedata.normalize("NFC", s) for s in nfd])]
        print(f"   {l}: NFC {c[0]} | NFD {c[1]} ({c[1] / c[0] - 1:+.2%}) | NFD->NFC {c[2]}")

    print("9. 'tok/char confirms tok/word': same numerator, so not independent; other units disagree")
    t = {l: sum(len(encode(s)) for s in x) for l, x in data["flores"].items()}
    for unit in ("codepoints", "bytes", "graphemes"):
        d = {l: t[l] / sum(units(s)[unit] for s in x) for l, x in data["flores"].items()}
        print(f"   gpt2 hin/eng tokens per {unit:<10} = {d['hin'] / d['eng']:.2f}")

    print("8. random.seed(1337) is dead code: output identical under another seed")
    fertility.random.seed(1)
    a = fertility.analyze(data["sample"]["hin"], encode)
    fertility.random.seed(2)
    assert a == fertility.analyze(data["sample"]["hin"], encode)
    print("   identical")


if __name__ == "__main__":
    main()
