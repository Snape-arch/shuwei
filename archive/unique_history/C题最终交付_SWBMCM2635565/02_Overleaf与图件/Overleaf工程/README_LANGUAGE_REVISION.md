> Historical language-pass notes. The current evidence-scope edition is described in README_RISK_REVIEW.md and QA/risk_review_checks.json.

# Final English paper — 2026-11-23

The manuscript incorporates the initial 67-item sentence review, the subsequent
author corrections, and the final list of 102 specific language-review positions.
This is the final language version. Accurate passages outside that finite list
were retained, apart from the requested terminology and citation-spacing checks.

The final pass clarifies subjects, statistical descriptions, information access,
uncertainty terminology and compressed appendix prose. It preserves precise
results and the limits on reused tests, same-pool assignments, adaptive allocation,
tail performance, runtime and transfer to new environments. Codex assistance
remains disclosed.

Models and experiments were not changed. All 56 displayed mathematical blocks,
table values, bibliography entries and citation order remain unchanged. One
inline trial-count expression contained a transcription error: it omitted the
method count and read 3 x 5 x 30 = 24,750. It now reads
55 x 3 x 5 x 30 = 24,750. The reported total and the experiments were already
correct. The exception is recorded in `QA/final_language_checks.json`.

The same check records one added chapter number in the phrase `Problem 1`.
All remaining numerical tokens and inline mathematics match the pre-edit paper.
Research code, models, figure artwork, figure data and fonts retain their hashes.

The resource gate still requires at least a 1% reduction in pooled training-CV
MSE and a reduction in at least two of three folds; the latter need not reach 1%.
Additional seeds and comparisons were fixed in the local experiment protocol
before the precision extension. The bottom-20% statistic describes trials, while
the bootstrap resamples assignment-seed blocks.

The main paper has 25 pages, including summary, contents and references, followed
by 11 appendix pages. The summary remains on page 1. Body font, line spacing,
margins and mathematical formatting are unchanged. Pagination guards prevent
isolated lines and words split across a page boundary.

Compile `main.tex` with XeLaTeX. The final Overleaf ZIP contains only the active
build, figure-generation and QA scripts; historical authoring scripts remain in
the local editing archive. See `QA/final_checks.json` and
`QA/final_language_checks.json` for verification records.

## Final support-material edition

The full submission now embeds a two-page AI Tool Usage Report after the references, adds the tool reference and identifies assisted material. The main paper remains 25 pages, with 13 scientific appendix pages; total 40. No model or result was changed. Tool: Codex / GPT-6.1 Sol; model release: 2026-09-29.
