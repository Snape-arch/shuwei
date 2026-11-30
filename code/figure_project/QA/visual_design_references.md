# Visual Design References and Original Contributions

The figures are original vector reconstructions from this study's frozen data.
No published figure, photograph or graphical component has been copied into the paper.

Primary design guidance:

- [Nature Portfolio: Preparing Figures — Our Specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/).
- [Nature Synthesis: Figuring It Out](https://www.nature.com/articles/s44160-022-00067-8).

The Nature guidance supports readable panel labels, accessible color choices,
explicit axis units and editable vector artwork. Our sizes are adapted for a
single-column A4 competition report; the body remains 12-point Times New Roman.
The user's supplied architecture examples informed the layered arrangement of
the overall framework. Content and connections follow the actual implementations.

Literature searched for mechanism/evidence organization includes
[Allard et al., Nature Communications (2026)](https://www.nature.com/articles/s41467-026-70256-y)
and [Distributionally Robust Free Energy Principle for Decision-Making](https://www.nature.com/articles/s41467-025-67348-6).
Publisher full-figure pages were not accessible in this environment; the design
does not claim to reproduce their specific layouts.

## What Changed

1. A new three-stage overall framework replaces the old sparse flow diagram.
2. Separate environment memory curves and paired 0.5/2-second projections expose
   the evidence for damping, rather than implying a measured physical autocorrelation.
3. Point error, density and empirical coverage use separate panels.
4. Capture-time updates and resource/action gates share one mechanism plate;
   repetitive online/offline boxes and the old standalone timeline are removed.
5. Resource cells show only observed combinations. The timing example is selected
   by a legal action flip in identifier order, not by error improvement.
6. The redundant scheduling flow is replaced by actual family posterior traces and
   matched Gantt schedules. The fixed example has equal punctuality and is labeled
   accordingly; it does not substitute for the paired average-gain intervals.
7. Work counts and wall-clock timing have separate axes and ablation baselines.
8. Search grids and mapping sensitivity remain diagnostic appendix figures.

Every plotted input and example-selection rule is recorded in
`figure_source_manifest.json` and `figure_manifest.json`.
