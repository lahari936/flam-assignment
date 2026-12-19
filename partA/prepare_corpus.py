"""Build the 8-language parallel eval corpus from an extracted FLORES-200 tarball.

Usage: python partA/prepare_corpus.py <path-to-flores200_dataset>
Source: https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz (CC BY-SA 4.0)
"""
import sys
import unicodedata
from pathlib import Path

LANGS = {"eng": "eng_Latn", "hin": "hin_Deva", "mar": "mar_Deva", "ben": "ben_Beng",
         "kan": "kan_Knda", "tam": "tam_Taml", "tel": "tel_Telu", "mal": "mal_Mlym"}


def main(src):
    out = Path(__file__).parent / "corpus"
    out.mkdir(exist_ok=True)
    counts = {}
    for short, code in LANGS.items():
        lines = []
        for split in ("dev", "devtest"):
            text = (Path(src) / split / f"{code}.{split}").read_text(encoding="utf-8")
            # split("\n"), not splitlines(): U+2028 inside a sentence must not break alignment
            lines += [unicodedata.normalize("NFC", s.strip()) for s in text.rstrip("\n").split("\n")]
        assert all(lines), f"{short}: empty line would break alignment"
        (out / f"{short}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        counts[short] = len(lines)
    assert len(set(counts.values())) == 1, f"not parallel: {counts}"
    print(counts)


if __name__ == "__main__":
    main(sys.argv[1])
