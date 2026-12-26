# Reproducing the article

**Minimax prediction from repeated binary reports with unknown sources**

## Start here

Unpack the review archive into one directory. Keep the file names and open a terminal there. Use Python 3.10 or newer with assertions enabled. The fixed checks run offline with the standard library. They use no survey responses, empirical data or random sampling.

```sh
python -I -B reproduce.py
```

A successful run ends with `Verified 25 rows across Tables 1-3 and 17 plotted points in Figure 1.` The script runs the five checks below in separate Python processes. It then compares their outputs with the tables and the marker coordinates in `AnonymousPrediction.tex`. The comparison uses the printed rounding of the tables and a tolerance of 0.0051 TeX point for the vertical coordinates. It does not compare the pixels of the PDF.

## Individual checks

| Command for the unpacked archive | What to check |
|---|---|
| `python -I -B check.py --baseline 08.csv` | The 12 baseline posterior pairs, 25 and 140 set partitions, four rows of Table 2, finite band inequalities and likelihood-ratio comparisons. |
| `python -I -B finite.py` | The exact polynomial identities and root brackets for Appendix A.1, followed by certificates for 6 through 40 sources. |
| `python -I -B bounds.py` | All five rows of Table 1. At 100,000 sources and 180,000 reports the guaranteed gain is 0.01283114. |
| `python -I -B window.py` | The 16 enclosures of Table 3. At `h = 1` and `q = 0.70` the hidden-list limit lies in [0.0875058, 0.0875100]. The revealed-list value 0.075 follows from Theorem 3. |
| `python -I -B audit_window.py` | 96 exact conditional-mean and reflection identities, a parity diagnostic and a direct convolution for an unequal pair at `q = 0.75`. |

The file `08.csv` contains deterministic two-source examples. The old baseline compares a posterior counting each source once with the posterior obtained by counting every report independently. In the full research tree, `check.py` reads the original table from its usual location when no argument is supplied. The combined command works in either layout.

The parity diagnostic compares a rounded Gaussian with two count distributions at the same sample size and total number of reports. At 32,768 sources the distances are approximately 0.500000000 and 0.000810717. The unequal-pair calculation tests a specified prior, with limiting raw risk about 0.0721947566. These two diagnostics use floating point. Neither certifies a worst-case value. The analytical arguments are in Sections 3–6.

## Inspecting the second window

```sh
python -I -B window.py --h 1 --q 0.70
```

In `window.csv`, distances and paired shifts use thousandths, shift masses use billionths and forecast levels use millionths. Each row is a feasible prior and forecast. Appendix C explains the tail bounds, interpolation and quadrature errors. The fixed verification uses integers and fractions. Optimizer convergence is not required.

For an optional search at a new location, install NumPy and SciPy in the chosen Python environment and run, for example, `python -I -B window.py --h 0.837 --q 0.70`. The output is an enclosure. Different versions can produce different candidate witnesses. Candidate search leaves `window.csv` unchanged. For non-grid distances the program brackets by monotonicity. The bounds on the disclosed value can be wider when the accuracy is below the cutoff in Theorem 3.

## Typesetting

The LaTeX file contains its own bibliography and vector figure. Use pdfLaTeX with Latin Modern, AMS packages, booktabs, xcolor, geometry and hyperref. Run the following command three times in the unpacked directory to resolve cross-references. Use a working copy to keep the supplied PDF intact.

```sh
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error AnonymousPrediction.tex
```

The supplied build uses pdfTeX 1.40.27 from TeX Live 2025. The numerical checks were run with CPython 3.12.10. The optional search was tested with NumPy 2.4.6 and SciPy 1.17.1. Different TeX installations may change pagination. In the archive, `SHA256SUMS` lists the distributed files before recompilation.
