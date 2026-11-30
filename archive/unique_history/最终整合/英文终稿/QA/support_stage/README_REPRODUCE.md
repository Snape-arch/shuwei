# Team SWBMCM2635565 — Supporting Material

This archive accompanies CSWBMCM2635565.pdf. It contains authored research code,
frozen models/configurations, trial-level outputs, selected complete event logs,
and the self-contained vector-figure project. No model was retrained for English
translation or figure redesign.

## Environment and quick verification

The recorded environment is Windows 11 x64, Python 3.14.2. Install the exact
versions in research/requirements_frozen.txt in a clean environment. OR-Tools
9.15.6755 is required by legacy module imports even though the final feedback
rolling policy does not invoke its CP-SAT solver. Existing Windows native
libraries and their C/C++ sources are included. Other platforms need recompilation.

```text
python -m pip install -r research/requirements_frozen.txt
cd research
python -X utf8 smoke_interfaces.py
```

The quick check exercises the Q1 causal predictor, Q2 state-only decision
interface and one legal Q3 trial. It does not rerun every historical experiment.
The delivered copy passed these checks using the declared OR-Tools dependency.

## Frozen interfaces

- Q1: FinalPredictor, six-dimensional keypoint-0 state per hand, gamma=4,
  fixed source Q/R, Student4 density and empirical regions.
- Q2: FrozenObservationPolicy, finite-horizon moment-surrogate DP, paired
  action-gap splines, resource selection and action-level support gates.
- Q3: feedback_adaptive, prefix duration model, per-trial family-shift posterior
  and adaptive 16/32/64 common-scenario rolling decisions.

Exact module and configuration paths are listed in research/MODEL_REGISTRY.json.
Original research directory names are preserved to keep imports and relative
model paths valid; historical alternatives do not override this registry.

## Evidence

audit_evidence/ contains the original Q2 primary checkpoint traces; all four Q3
trial-level datasets (validation, transfer, initial confirmation and precision);
complete official-validation event logs for the seven principal Q3 methods;
complete precision event logs for the final policy; and frozen audit/summary files.
Source identities in these logs are retrospective audit evidence, not policy inputs.

All common task metrics, including violating or censored outcomes, are retained
in the trial tables. Test re-evaluation and locally fixed additional seeds remain
distinct from organizer-issued final tests or entirely new environments.

The original roughly 5.8 GB competition archives are intentionally not repeated.
Full preprocessing/retraining requires those supplied archives and regenerated
caches using the included processing/research scripts. This compact archive
does not contain every historical training bank or every failed candidate's
complete event history. Those remain in the separate complete research archive.
Use a fresh extracted directory when rerunning scripts because historical
scripts write to their original output locations.

## Figures and paper

From figure_project/, run python scripts/make_figures.py to regenerate all ten
figure groups from the bundled frozen tables. PDF/SVG/PNG outputs are supplied.
The selection rules for illustrative examples are recorded in QA manifests.
For LaTeX editing/compilation use the separate CSWBMCM2635565_Overleaf.zip;
its root main.tex and fonts/ directory are ready for XeLaTeX.
