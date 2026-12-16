# Temporary Loss of Eligibility and Bias in Cross-Sectional HIV Incidence Estimation

This repository contains the December 7, 2026 author-accepted V5 materials prepared for *Statistics in Medicine*. The submission TeX, shared bibliography and five figure files are in [manuscript/submission](manuscript/submission/). The [SHA-256 manifest](V5_SUBMISSION_SHA256.txt) identifies all eight files.

The local review snapshot described in the manuscript is available on the GitHub review branch `release/statistics-in-medicine-v5`. The version name identifies the submission reviewed by the authors. Journal publication and a tagged software release are separate events.

## Reproduce V5

From a checkout of this branch, install the Python dependencies and a LaTeX distribution with latexmk and Biber. Run these commands from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
shasum -a 256 -c V5_SUBMISSION_SHA256.txt
make verify
python analysis/postrelease_sensitivity.py
make sim
```

The build writes `outputs/submission/manuscript.pdf` and `outputs/submission/supplement.pdf`. The submission includes the three main figures as separate PNGs. The supplement embeds its two figures. The earlier Markdown and preprint targets build historical documents.

The general cancellation result uses the full susceptible movement history. Under the other hypotheses of Corollary 2, acquisition weighting preserves the historical observability probability precisely when the acquisition–continuation covariance is zero. Corollary 2a gives separate CTMC conditions. Corollary 3 pools strata using observable susceptible counts under common sampling and assay calibration. The direction of mortality-related bias depends on entry and susceptible replacement.

- [Assumptions and theorem dependencies](docs/ASSUMPTIONS.md)
- [Computational verification, S9 and Table S5](docs/REPRODUCE.md)
- [Data access and fixtures](data/README.md)
- [Version and source provenance](docs/PROVENANCE.md)

Production code is in `src/`. The fixed-spell S9 illustration is in `analysis/postrelease_sensitivity.py`. The [extended chain](experiments/README.md) is exploratory. The participant-level CEPHIA CSV is obtained separately for the empirical calibration and its tests.

Use [CITATION.cff](CITATION.cff) to cite the software. The repository code is distributed under the [MIT license](LICENSE).
