# Team SWBMCM2635565 — runnable supporting material

The tested platform is Windows x64 with Python 3.14.2. Install the locked Python
dependencies in a virtual environment. No external vendor directory, original
workspace path, C compiler or API key is needed for the supplied Windows runtime.

```text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements_locked.txt
.venv\Scripts\python.exe -X utf8 run_delivery.py --mode verify
.venv\Scripts\python.exe -X utf8 run_delivery.py --mode all
```

`INSTALL_AND_RUN.cmd` performs environment creation, installation and the full
run. Installation needs an internet connection; the subsequent experiments use
only the included files. All outputs go to `generated/` unless `--output` names
another directory. Python package installation and numerical execution require
no OpenAI account or paid API calls.

## Verified modes

| Mode | Work actually executed |
| --- | --- |
| `verify` | dependency/integrity checks, causal Q1 prediction, Q2 decision API, Q3 protocol equivalence and one valid trial |
| `q1` | frozen Q1 forecasts on validation and reused test observations; RW3 comparison; Student-t/Gaussian calibration comparison |
| `q2` | all six principal policies on 413 validation and 772 reused-test windows, including path-region summaries |
| `q3` | final policy on the 450 official validation case/mapping/seed combinations |
| `q3-full` | the 450 validation trials plus the fixed 1,800 precision-extension trials |
| `reproduce` | verify, Q1, Q2 and the 450-trial Q3 evaluation |
| `all` | verify, Q1, Q2, all 2,250 Q3 trials and rebuilding the ten figure groups |

Recomputed values are compared with the frozen outputs, excluding measured
runtime because runtime depends on the machine. Constraints and invalid actions
are checked. These checks do not claim independent unseen-environment testing.

## Included inputs and source

- `research/`: the authored research source, original directory layout, fixed
  configurations, fitted models, numerical libraries and result tables.
- The three slim observation Parquet files retain every one of the 132,140
  single-hand observations, timestamps, coordinate values, flags and eligibility
  fields needed by the final Q1/Q2 algorithms, without numerical rounding.
- Q3 prefix banks, duration models, common task metadata and fixed assignments
  are included. Hidden audit identities are not passed to the decision policy.
- `audit_evidence/`: trial tables, primary observation traces, selected complete
  event logs and original audit outputs.
- `figure_project/`: plotting source and frozen inputs. Running `all` creates
  PDF/SVG/PNG artwork in `figure_project/figures/`.
- `provenance/`: original hash manifests and a record of annotation/loader
  adaptations. Model coefficients and numerical DLLs are unchanged.

The roughly 5.8 GB official raw archives are not duplicated, as permitted by the
contest format rules. Full raw-data preprocessing or refitting of every historical
candidate requires those archives and the research-stage data preparation steps.
The supplied `all` command reproduces the frozen final models and stated principal
comparisons; it does not retrain every historical model or rerun all 39,690 research
trials. Historical drafting/setup scripts are retained for provenance and are not
the final execution entry points. Use `run_delivery.py` for the verified path.

## Portability and disclosures

Windows numerical DLLs depend only on KERNEL32 and msvcrt. Their checksums are
validated before loading. Their C/C++ sources are supplied. Other platforms need
a compatible C compiler and were not verified in this delivery.

AI-assisted files identify OpenAI Codex, GPT-6.1 Sol, OpenAI and the model release
date 2026-09-29. `AI_TOOL_USAGE.md` records the actual assistance. Packaging added
comments and replaced six machine-specific compile/load paths; the original
experimental seals are retained, and hash-only metadata was transparently resealed.

## Evaluation-history audit

`audit_evidence/evaluation_history/` retains original within-round freeze records,
later reused-test declarations, the fixed precision-extension registration and
the sources for the paired-effect and timing summaries. `REVIEW_CHECKS.json`
recomputes the 27 environment-paired bootstrap comparisons. These records do not
restore unseen-test status after development on previously inspected splits.
This evidence supplement changes no policy, parameter, model or numerical kernel.
