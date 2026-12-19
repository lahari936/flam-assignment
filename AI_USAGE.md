# AI usage

Claude Code (Claude) did the work in this repository in one session: it wrote the scripts, ran the experiments,
and drafted the notebook and every write-up. My input was the task and approval of the downloads.

Where the AI went wrong or had to correct itself (details in `NOTEBOOK.md`):
- Its first audit script crashed on Windows while printing Hindi (cp1252 console).
- Its first NFC check on FLORES proved nothing, because the prep script had already applied NFC.
  It added an NFD experiment.
- Speeds in the Part C memo are its assumptions, not measurements.
