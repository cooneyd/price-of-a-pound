# The Price of a Pound: replication files

Code, data and results for

> Cooney, Derek (2026). *The Price of a Pound: How U.S. Rules Valued the Size and Weight of Electric Vehicles,
> 2022–2025.* Working paper. https://doi.org/10.5281/zenodo.24703064

The paper puts every U.S. rule that made an electric vehicle's value depend on its size, weight or class
(2022–2025) on one scale, tests whether manufacturers moved vehicles to the largest notch, and studies the
effect of the rules on the mix of small and large EVs in a calibrated product-line model. The paper's PDF is
in `paper/main.pdf`.

## Main findings

- **Slopes.** Per 1,000 lb of inertia weight across MY2024 BEVs, the clean vehicle credit's battery-sourcing
  cost taxed weight by about \$380 (at a \$20/kWh compliance premium); the GHG standards subsidized it by
  about \$300–450 at \$40/ton. The 2022–2024 battery price fall cut the cost of 1,000 lb by about \$570.
- **GHG credit price bound.** Tesla's regulatory-credit revenue bounds the average GHG credit price it
  received at about \$100/ton (2021–2024).
- **Notches.** Crossing 6,000 lb gross vehicle weight rating (GVWR) was worth \$1,700–3,000 in present value
  for a \$70,000 business purchase in 2024 under the Section 280F depreciation caps.
- **Bunching at 6,000 lb GVWR.** In hand-collected MY2024 ratings (`data/hand/gvwr_my2024.csv`), ratings
  bunch just above the line: 32 of 47 ratings within 150 lb sit above it (p = 0.009), 8 of 9 among BEVs.
  Several compact electric SUVs are rated a few pounds over the line, some at exactly 2,725 kg (6,008 lb).
- **Product mix.** In a calibrated duopoly-plus-import-fringe model, the clean vehicle credit raised the
  small-EV share; the assembly rule, the standards gradient and cheaper batteries lowered it. The model is
  read for signs, which hold across a parameter grid; it is not used to rank magnitudes.

## Layout

| Path | Contents |
|---|---|
| `data/raw/` | Public source files, unmodified (EPA MY2024 fuel economy and footprint data, EPA Trends table A2, fueleconomy.gov vehicles file) |
| `data/hand/gvwr_my2024.csv` | Hand-collected MY2024 GVWR and curb weights (source: iseecars.com listings), samples fixed in advance from EPA data |
| `data/processed/` | Derived files built by `code/analysis/` |
| `data/DATA_SOURCES.md` | Download log: source, date, URL, cleaning |
| `code/analysis/` | Measurement scripts (weight, battery energy per mile, GHG credit gradient, GVWR lines and bunching test, price-of-a-pound wedges) |
| `code/model/` | Product-line model, calibrations and experiments. Calibration v6b (`calib_v6.py`, `experiments_v6b.py`, `robustness_v6b.py`) is the one in the paper; earlier versions are kept for the record |
| `code/paper_tables.py`, `code/paper_figures.py` | Generate the paper's model tables, in-text numbers (`paper/numbers.tex`) and figures from `results/` |
| `results/` | Model and analysis outputs, with run logs in `results/logs/` |
| `paper/` | LaTeX source (pdfLaTeX + BibTeX) and compiled PDF |
| `notes/` | Project log, limitations, findings status, and retired drafting notes. `notes/project-log.md` records decisions, corrections and a pre-specified test plan for the GVWR bunching test |
| `literature/sources.md` | Every citation with its verification status |

## Reproducing

Python environment is pinned with [uv](https://docs.astral.sh/uv/):

    uv sync
    uv run python code/analysis/build_bev_my2024.py      # rebuild processed MY2024 BEV file
    uv run python code/analysis/gvwr_bunching.py          # bunching test
    uv run python code/paper_tables.py                    # model tables and numbers.tex from results/
    uv run python code/paper_figures.py                   # figures

Re-running the model from scratch is slow (the v6b experiments take about 10 minutes and the robustness grid
about 50 minutes on two cores). Model runners save progress and resume where they stopped:

    uv run python code/model/experiments_v6b.py 0.294 11 19 1.9 31.0 22.5 0 1
    uv run python code/model/robustness_v6b.py 19 1.9 31.0 22.5 0 1

## Use of AI

The research was carried out with substantial assistance from Claude, an AI model made by Anthropic; see the
Disclosures section of the paper. The notes folder is left as it was during the work, including retired
drafting flags, so the decisions can be checked.

## Citation

See `CITATION.cff`, or cite the paper's DOI above.

## License

- **Code** (`code/`, `pyproject.toml`, `uv.lock`): MIT License; see `LICENSE`.
- **Data, results, paper, figures and notes** (`data/processed/`, `data/hand/`, `results/`, `paper/`, `notes/`,
  `literature/`): Creative Commons Attribution 4.0 International (CC BY 4.0); see `LICENSE-CC-BY-4.0.txt`.
  Reuse is permitted with credit to the paper above.
- **Raw source files** (`data/raw/`) are U.S. government data (EPA, fueleconomy.gov) included unmodified for
  convenience; they are not covered by these licenses and remain subject to their sources' terms.
- The GVWR and curb-weight figures in `data/hand/gvwr_my2024.csv` are manufacturer ratings transcribed from
  public listings (iseecars.com); please credit that source as well as this repository.
