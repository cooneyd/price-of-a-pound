# Economic Analysis of Regulation — EV lineup paper

**Target:** NBER conference "Economic Analysis of Regulation", Cambridge, MA, Fri May 7, 2027
https://www.nber.org/calls-papers-and-proposals/economic-analysis-regulation

| Item | Date |
|---|---|
| Paper upload deadline | Tue Feb 9, 2027, midnight ET |
| Presenter notification | early March 2027 |
| Conference | May 7, 2027 |

Call notes: theory and empirical both welcome; early-career and non-NBER authors welcome;
listed topics include regulation of product attributes as non-tariff barriers, cross-country
differences in regulation, and regulation and innovation. Do not submit a paper that will be
published before May 2027. Questions: confer@nber.org

## Working question
Why do US EV model lineups skew large and expensive, and how do regulation, trade barriers,
fixed costs, and demand-side factors interact to produce that? Positive/theoretical analysis only;
**no policy recommendations.**

## Folder map
- `notes/project-log.md`   decisions, hypotheses, corrections, next steps (read this first)
- `notes/limitations.md`   running list of limitations to state in the paper
- `notes/findings.md`      current status of every result: robust / not robust / predictions
- `literature/sources.md`  every citation, with a verification status
- `data/DATA_SOURCES.md`   candidate and confirmed data sources; `raw/` untouched, `processed/` derived
- `code/model/`            numerical model sketches
- `paper/`                 AEA-format LaTeX source; final PDF built in Overleaf

## Setup and version control
- Python environment: managed with `uv` from `pyproject.toml` + `uv.lock` (exact pinned versions). Keep the
  environment OUTSIDE this folder (it is ~600 MB of small files and the working environment resets between sessions):
      export UV_PROJECT_ENVIRONMENT=$HOME/.venv-ev
      uv sync                      # ~15 s on a fresh machine
      uv run python code/model/model_v3.py   # built-in verification checks
  Reproducibility check (2026-10-08, new PC): regenerated results/map3_lambda_norm_K.csv is identical to the commit.
- Compute limits (Claude's local workspace, both PCs): commands stop at ~3 min and background jobs do not survive.
  Model runners are resumable (code/model/checkpoint.py; duopoly_cells.py its own way): rerun until DONE, so they
  run locally in ~3-min chunks. The cloud workspace (~10 min commands, background jobs persist) remains an option.
- The folder is a git repository (branch `main`). Commits are made on request. Git must be able to delete its own
  temporary/lock files, so a session using git needs file-deletion permission for this folder (resets on reconnect).
- Do not open-and-save files in `data/raw/` with Excel; it rewrites CSVs.

## Conventions
- Every citation carries a status in `literature/sources.md`: FOUND (seen in a search result this
  project), or FROM-MEMORY-UNVERIFIED. Nothing from the second group goes in the paper until checked.
- Speculative claims are labeled as such in notes. Corrections get logged, not silently overwritten.
- `data/raw/` is never edited by hand.
