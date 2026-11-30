# Team SWBMCM2635565 — English Paper

Upload the ZIP as a new Overleaf project. Select `main.tex` and **XeLaTeX**.
The `fonts/` directory supplies the actual Times New Roman faces used in the paper.
Keep those files with the project. Figures are pre-rendered editable vector PDFs;
Python execution is not needed for Overleaf compilation.

This version incorporates the reviewed language revision dated 2026-11-23.
Models, experimental settings, numerical results, equations and references are
unchanged. See `README_LANGUAGE_REVISION.md` for the scope of the revision.

## Editing

- Summary, title, team number and formatting: `main.tex`.
- Main text and appendices: `sections/`.
- Tables: `tables/` (some tables are embedded in their section).
- Vector figures: `figures/*.pdf` and `figures/*.svg`.
- Frozen figure inputs: `figure_data/`.
- Bibliography: `references_core.bib`; citations use BibTeX `unsrt`.

## Rebuilding locally

Install the scientific Python dependencies and a TeX distribution with XeLaTeX.
From this project:

```text
python scripts/make_figures.py
python scripts/build_english.py
python scripts/qa_english.py
```

`write_translation.py` and `write_appendices.py` are historical authoring scripts.
Do not run them to build the current paper: they would recreate the initial
translation and overwrite the reviewed prose. Edit `main.tex` and `sections/`
directly, then run `build_english.py`.

The figure script uses bundled frozen data by default. `--collect` is an optional
workspace-only refresh from the original research directory, and is not required
to regenerate any figure in this ZIP. Arial is used for scientific figure labels;
the supplied vector PDFs already embed its glyphs.

The separate `CSWBMCM2635565fj.zip` contains research code, frozen models and audit
evidence. Main models and reported experiments were not refitted for translation
or graphic redesign. New mechanism illustrations are distinguished from average
performance evidence in the captions.

The package has been compiled locally using its included fonts. It has not been
uploaded to an Overleaf account by the assistant.
