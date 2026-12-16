# Reproducing the Statistics in Medicine V5 submission

Clone the review branch and follow the environment setup in the [README](../README.md).

```sh
git clone --branch release/statistics-in-medicine-v5 https://github.com/Nyx-Dynamics/nyx-eligibility-dynamics.git
cd nyx-eligibility-dynamics
```

| Check | Command | Evidence |
| --- | --- | --- |
| Source integrity | `shasum -a 256 -c V5_SUBMISSION_SHA256.txt` | Both TeX files, shared bibliography and five PNG files match the December 7 acceptance manifest. |
| Unit, regression and slow simulation tests | `make verify` | The acceptance environment with the original CEPHIA CSV passed all 79 tests. The empirical refit requires that CSV. |
| Non-Markov examples | `python -m pytest tests/test_history_cancellation.py tests/test_recidivism.py` | History selection, reference equilibrium, positive cancellation, the S9 covariance weight and the separately implemented recidivism simulation. |
| S9 and Table S5 | `python analysis/postrelease_sensitivity.py` | Runs the existing phase sampler and independent survey replicates with seed 271828. Pan runs offline. The CEPHIA rows require the local input. |
| Pan cells and frozen simulation data | `make reproduce_pan figure-redraw` | Regenerates the nine Pan comparison cells and redraws the simulation comparison from the two archived CROI CSVs in `outputs/tables/`. |
| Assay calibration | `make empirical_phi` | Refits CEPHIA and compares the results with the frozen MDRIs. See [input instructions](../data/README.md). |
| Submission build | `make sim` | Uses latexmk and Biber on the eight frozen inputs. Acceptance produced 32 manuscript pages, 13 supplement pages and 32 distinct bibliography records. |

At 60 days in the history-selection illustration, 231,762 of 250,000 accepted infection phases ended observable. The fixed reference fraction is 0.92. The estimated weight was 1.00766087, with Monte Carlo SE 0.00056534 and 95% interval [1.00655280, 1.00876894]. The analytic weight was 1.00655451. For Table S5 use the multiplier-2 rows, the printed replicate SD and mean SE, and the final column for coverage of target incidence. Each cell uses 1,000 survey replicates. The fixed spells define a methodological example.

The production CTMC kernels, susceptible-pool growth calculation and historical weight are in `src/eligibility_dynamics.py`. The stratum denominator is exercised by `test_frailty_mixture_cancellation` in `tests/test_theorems.py`. Supplement S7 gives the centered-response expression for nonzero FRR. S9 evaluates it at zero and 1.5% FRR. The proof assumptions appear in the [dependency audit](ASSUMPTIONS.md).

`make croi-figure` reruns the original large simulation. The committed comparison data support a redraw in seconds. The five submission PNGs are the accepted assets and are tracked by checksum separately from plotting-library renderings. Simulation agreement is a numerical check on the proofs.
