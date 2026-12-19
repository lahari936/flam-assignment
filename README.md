# The Audit

| path | contents |
|---|---|
| `NOTEBOOK.md` | chronological lab notebook |
| `AI_USAGE.md` | how AI was used |
| `partA/` | corpus prep, audit experiments, corrected analysis, [memo](partA/memo.md), [write-up](partA/README.md) |
| `partB/` | [answers](partB/answers.md), calculator, log and spec |
| `partC/memo.md` | decision memo |

## Run

Python 3.14 (3.11+ should work; only 3.14 was tested).

```
pip install -r requirements.txt
python partA/audit.py
python partA/analyze.py
python partB/calc.py
```

The corpus is committed. Tokenizer files download on first run.
