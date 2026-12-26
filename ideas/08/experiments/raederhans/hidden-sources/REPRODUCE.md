# Reproducing the article

**Two Critical Windows and the Value of Disclosure in Anonymous Forecast Aggregation**

## Start here

Work in this experiment directory or in a fresh directory containing the unpacked review bundle. Keep the filenames unchanged. Use Python 3.10 or newer with assertions enabled. The fixed checks run offline with the standard library. They use no survey responses, empirical data or random sampling.

```sh
python -I -B reproduce.py
```

A successful run ends with `Verified 25 rows across Tables 1-3 and 17 plotted points in Figure 1.` The script runs the five checks below in separate Python processes. It then compares their outputs with the tables and the marker coordinates in `AnonymousPrediction.tex`. The comparison uses the printed rounding of the tables and a tolerance of 0.0051 TeX point for the vertical coordinates. It does not compare the pixels of the PDF.

## Individual checks

| Command for the unpacked archive | What to check |
|---|---|
| `python -I -B check.py --baseline 08.csv` | The 12 baseline posterior pairs, 25 and 140 set partitions, four rows of Table II, Proposition 1, finite band inequalities and likelihood-ratio comparisons. |
| `python -I -B finite.py` | The exact polynomial identities and root brackets for Appendix A, first subsection, followed by certificates for 6 through 40 sources. |
| `python -I -B bounds.py` | All five rows of Table I. At 100,000 sources and 180,000 reports the guaranteed gain is 0.01283114. |
| `python -I -B window.py` | The 16 enclosures of Table III. At `h = 1` and `q = 0.70` the hidden-list limit lies in [0.0875058, 0.0875100]. The revealed-list value 0.075 follows from Theorem 3. |
| `python -I -B audit_window.py` | 96 exact conditional-mean and reflection identities, a parity diagnostic and a direct convolution for an unequal pair at `q = 0.75`. |

The repository input `screening/08.csv`, copied as `08.csv` in the bundle, contains deterministic two-source examples. The old baseline compares a posterior counting each source once with the posterior obtained by counting every report independently. In the full research tree, `check.py` reads the original table from its usual location when no argument is supplied. The combined command works in either layout.

For Proposition 1, `check.py` computes the disagreement from the unconditional count masses of each list and subtracts its own partition-aware risk in the regret calculation. It compares this result with the loss of the mixed count posterior for the five weights 0, 1/4, 1/2, 3/4, 1 and the computed prior in each of four games. All identities use rational arithmetic. The optimized prior can coincide with an endpoint. For five sources and exact copies the code also checks the two different posteriors at count two and equality of the two minimax values.

The parity diagnostic compares a rounded Gaussian with two count distributions at the same sample size and total number of reports. At 32,768 sources the distances are approximately 0.500000000 and 0.000810717. The unequal-pair calculation tests a specified prior, with limiting raw risk about 0.0721947566. These two diagnostics use floating point. Neither certifies a worst-case value. The analytical arguments are in Sections III–VI.

## Inspecting the second window

```sh
python -I -B window.py --h 1 --q 0.70
```

In `window.csv`, distances and paired shifts use thousandths, shift masses use billionths and forecast levels use millionths. Each row is a feasible prior and forecast. Appendix C explains the tail bounds, interpolation and quadrature errors. The fixed verification uses integers and fractions. Optimizer convergence is not required.

For an optional search at a new location, install NumPy and SciPy in the chosen Python environment and run, for example, `python -I -B window.py --h 0.837 --q 0.70`. The output is an enclosure. Different versions can produce different candidate witnesses. Candidate search leaves `window.csv` unchanged. For non-grid distances the program brackets by monotonicity. The bounds on the disclosed value can be wider when the accuracy is below the cutoff in Theorem 3.

## Typesetting

The article is self-contained. Its bibliography and vector figure are in `AnonymousPrediction.tex`. The review copy uses the IEEEtran journal class in single-column, 11-point, draftclsnofoot mode. The two-column preview uses the default journal layout. Neither includes an author block. Use pdfLaTeX with IEEEtran 1.8b, the Times text fonts, Latin Modern typewriter, AMS packages, booktabs, graphicx, xcolor, cite and hyperref. Use a working copy. Run each command three times to settle the references.

```sh
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error AnonymousPrediction.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -jobname=TwoColumn '\def\TwoColumn{1}\input{AnonymousPrediction.tex}'
```

The second command works in PowerShell and POSIX shells. Rename `TwoColumn.pdf` to `AnonymousPrediction-TwoColumn.pdf` to match the preview in this directory. The supplied pdfTeX 1.40.27 build from TeX Live 2025 has 41 review pages and 18 two-column pages. The same source provides both layouts. Different installations can affect pagination. The numerical checks used CPython 3.12.10. The optional candidate search was previously tested with NumPy 2.4.6 and SciPy 1.17.1.

## Standalone review bundle

From this experiment directory in a checkout, run the following with a new output filename outside the tracked materials.

```sh
python -I -B review_bundle.py ../../../../../runs/08-review.zip
```

The bundle uses an explicit file list. It contains the current source and two layouts, this guide, the five numerical checks and their driver, the integer witnesses, the two-source baseline, and `SHA256SUMS`. The manifest records the supplied bytes before any recompilation. The research history, literature search and early drafts are kept separately in the repository. The script refuses to overwrite an existing archive.
