# AI usage

Claude Code (Claude) wrote the scripts, ran the experiments, and drafted the notebook and write-ups in one session.
I gave it the task and approved the downloads.

## My review

**I inspected the math behind the results, redid some of the calculations by hand, and re-verified the results
before submitting.** In most of what I checked I found no flaws, and the code Claude wrote looked sound to me.
I submitted the work.

## Where the AI went wrong or had to correct itself

Details are in `NOTEBOOK.md`.

- Its first audit script crashed on Windows while printing Hindi (cp1252 console).
- Its first NFC check on FLORES proved nothing, because the prep script had already applied NFC.
  It added an NFD experiment.
- Speeds in the Part C memo are its assumptions, not measurements.
