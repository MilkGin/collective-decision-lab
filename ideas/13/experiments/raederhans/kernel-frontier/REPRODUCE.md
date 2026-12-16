# Problem 13 · Review bundle · 15 December 2026

For the current review order, start with [README.md](README.md) and [NEXT.md](NEXT.md). The earlier assessment is retained in [Problem13-Next.md](Problem13-Next.md). The three English PDFs are review drafts. The accompanying priority.md is a targeted literature note. New work is kept separate from the snapshot previously reviewed in [PR 3](https://github.com/raederhans/collective-decision-lab/tree/a854f88861291360f5598ab91c47cf75126da61a/ideas/13/experiments/raederhans/optimal-wiring). The [external model review](https://github.com/raederhans/collective-decision-lab/blob/389ef138187979c4d25c575af15461bbef52734a/ideas/13/experiments/raederhans/pr1-audit/ROUND2.md) concerns that earlier snapshot only.

## Reading and scope

- OptimalKernels.pdf (20 pages) covers the mean-only optimization, sharp stability, cut continuity and joint limit on simple graphs. It uses no degree-four certificate.
- PrescribedRows.pdf (18 pages) distinguishes a preassigned finite list from an atomless space with prescribed rows. Section 8 uses Theorem 5 of OptimalKernels.pdf for the last approximation statement. The support-face examples depend on the stated interpretation of the published conjecture.
- NetworkDuality.pdf (13 pages) concerns fixed retention, a rooted budget, the comparison with covering trees and an exact variational characterization. The degree-four calculations remain a separate supplement.
- The drafts contain analytic arguments. The programs check selected algebra, arithmetic and adversarial examples. They do not formally verify the manuscripts or establish novelty.

## Reproduce

For the main calculations use Python 3.12, SymPy 1.14 and SciPy 1.17 with assertions enabled. The rational splitting test is standard library only. From the extracted bundle run the following commands.

```sh
python -B checks/crossing_check.py
python -B checks/refine_check.py
python -B checks/row_grid.py
python -B degree4/reproduce.py --all
python -B degree4/mutate4.py
python -B checks/block_check.py
```

The full regression also needs a C++17 compiler. It uses g++ by default and respects the CXX environment variable. Omitting --all runs only the newer Python certificates. The mutation script changes temporary files and expects verifier failures with specific reasons. The degree4 directory includes the Python and C++ sources of the baseline needed to rerun the checks, with the revised verifier and attack tests in place. The fragment dual.tex belongs with the earlier manuscript. Read dual.md for the separate proof and contact tests.

The expected outputs in checks are crossing-results.txt, refine-results.txt, grid-results.txt, full-regression.txt and block-results.txt. The full-regression file combines the two degree4 commands. The block test covers only the restricted example in NEXT.md. The original center checks are also shown in degree4/verification4.txt. The search for approximate dual prices in row_grid.py uses HiGHS. An independent loop checks all dual columns in rational arithmetic after a global slack correction. Only the one-sided bounds labelled Vmax <= and Vmin >= are certified by the script, subject to the mathematical theorem. The values following LP ~ are numerical estimates. Different solver versions may change the last digits. Near criticality the reported finite meshes can give weak bounds.

## Typeset

Install XeLaTeX and Latin Modern fonts. From the papers directory run each command twice to resolve references.

```sh
xelatex -halt-on-error OptimalKernels.tex
xelatex -halt-on-error PrescribedRows.tex
xelatex -halt-on-error NetworkDuality.tex
```

SHA256SUMS records the SHA-256 hashes of the delivered files except the manifest itself. On systems with GNU coreutils, run `sha256sum --check SHA256SUMS` before regenerating outputs. PDF metadata can change on rebuilding.
