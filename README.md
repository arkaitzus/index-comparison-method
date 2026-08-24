# IPCM — Index Pairwise Comparison Method

Code accompanying the paper *"Beyond correlation: Assessing differences in
sustainable development indices through the Index Pairwise Comparison
Method"* (Usubiaga-Liaño & Chukova, *Social Indicators Research*).

## Abstract

> The number of composite indices, which are widely used to communicate
> complex, multidimensional phenomena such as sustainable development, has
> grown rapidly in recent decades. Yet quantitative comparisons between
> indices intended to measure similar or related concepts often rely on
> simple descriptive statistics and correlation analysis. Although these
> approaches reveal whether indices are broadly aligned at the aggregate
> level, they say little about whether they convey the same underlying
> message, or whether disagreement reflects genuine conceptual divergence,
> methodological design choices, or simple redundancy. This paper
> introduces the Index Pairwise Comparison Method (IPCM), which combines
> net wins and median differences to characterise both the direction and
> the magnitude of pairwise disagreement between indices, at index level
> and across common underlying dimensions. Applying IPCM to six prominent
> sustainable development indices shows that high correlation is not a
> reliable indicator of substantive agreement: despite generally high
> correlation coefficients, close to 70% of all pairwise comparisons
> reflect 'very large' disagreement. The SDG Index consistently scores
> countries more favourably than the other indices considered, pointing to
> differences in indicator composition and construction choices as a
> likely explanation. These findings suggest that IPCM offers a
> structured, complementary tool that should be used alongside correlation
> analysis and conceptual review, helping index developers and users
> assess whether new indices provide distinct, complementary, or largely
> redundant information in an increasingly crowded field.

## What's here

This repo implements IPCM and reproduces the paper's figures:

| Figure | What it shows |
|---|---|
| Figure 1 | Default IPCM plot — the disagreement classification legend |
| Figure 2 | IPCM results at index level, one panel per reference index |
| Figure 3 | Cross-index Pearson/Spearman correlation matrices (index level) |
| Figure 4 | IPCM results at dimension level (economy, society, environment) |
| Figure 5 | IPCM results binned by Pearson correlation range |
| Figure 6 | Pearson correlation vs. \|net wins\| and \|median difference\| |
| Figure SM1 | Cross-index correlation matrices, by dimension (supplementary) |

The results workbook (`ResultsFigures.xlsx`) also includes a
`disagreement_classification` sheet: one row per ordered index pair per
dimension, with net wins, median difference, and the disagreement band
(very small → very large) assigned to that pair — the same population
underlying Figures 5 and 6, with the classification made explicit rather
than only shown as background shading.

**Note on SSI:** SSI has no aggregate index score in the source data, so
it's absent from all `idx`-level comparisons (Figures 2, 3, and the
`idx`-level rows of `disagreement_classification`) — this matches how
the paper treats it, not a bug.

## Data

The six sustainable development indices used in the paper (SDGI, TPI, SSI,
GGI, HDI, GSCI) are **not included** in this repo — they're published by
their respective index developers and aren't ours to redistribute. To
reproduce the paper's exact results, download each index's country-level
data from its publisher and point `config/indices.yaml` at your local
copies (see the paper's Table 2 and supplementary Table SM1 for sources).

To let the pipeline run out of the box, `data/sample/` ships a small
**synthetic** dataset (20 countries, randomly generated) in the same
format the loader expects. Running the default config reproduces every
figure listed above, just with placeholder data — useful for checking the
method and the code, not for reproducing the paper's findings.

`data/templates/` ships one blank Excel template per index (SDGI, TPI,
SSI, GGI, HDI, GSCI), matching each index's actual published methodology:
paste raw indicator values into the shaded input cells, and the `idx` /
`economy` / `society` / `environment` columns recalculate automatically
via the formulas already built into each sheet. These templates are
public and contain no real data — only structure and formulas. A copy
filled in with real raw data becomes real data, though, so keep filled
copies in `data/real/` (git-ignored) rather than committing them.

## Installation

```bash
git clone https://github.com/arkaitzus/index-comparison-method.git
cd index-comparison-method
pip install -r requirements.txt
```

No packaging or install step for the code itself -- `scripts/run_analysis.py`
adds `src/` to the path itself, so cloning the repo and running it directly
(command line, or hitting Run in Spyder) is enough.

## Usage

```bash
python scripts/run_analysis.py --config config/indices.yaml
```

Figures and the underlying results workbook (`ResultsFigures.xlsx`, one
sheet per figure) are written to `outputs/` (configurable via
`output_dir` in the config file).

To point at your own data without touching any tracked file, copy
`config/data_paths.example.txt` to `config/data_paths.txt` (git-ignored)
and set `DATA_DIR` to the root folder holding your real index data:

```
DATA_DIR = /path/to/your/index/data/
```

Each index's real filename (relative to `DATA_DIR`) is already set in
`config/indices.yaml`'s `filename` field, matching the original data
layout — one subfolder per index under a common root. If your data
doesn't follow that layout, override any single index's full path
instead, in the same file:

```
SDGI_PATH = /path/to/SDGI_2010-2024.xlsx
```

Any index left unset falls back to the sample data. Alternatively, edit
`config/indices.yaml` directly:

```yaml
indices:
  sdgi:
    path: /path/to/SDGI_2010-2024.xlsx
    sheet: "2019"      # omit to fall back to the top-level `year`
```

## Method summary

For two indices *I1*, *I2* over a common set of countries, IPCM computes:

- **Net wins (direction):** `NW = (W − L) / N`, where *W*/*L* are the
  number of countries where *I1* scores higher/lower than *I2*. Ranges
  from −1 (always loses) to 1 (always wins).
- **Median difference (magnitude):** the median of the country-level
  score differences `I1 − I2`.

These are combined into a five-level disagreement classification
(very small → very large), weighting magnitude over direction
(`0.2·|NW| + 0.8·|MD|/100`), matching the paper's methodology section.
See `src/ipcm/metrics.py`.

## Running tests

```bash
pytest
```

## Citation

See [`CITATION.cff`](CITATION.cff).

## License

MIT — see [`LICENSE`](LICENSE).
