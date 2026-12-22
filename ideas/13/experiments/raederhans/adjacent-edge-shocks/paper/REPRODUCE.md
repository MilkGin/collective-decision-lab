# Replicating the classification

The attached files supplement *Uniformly most reliable graphs under adjacent-pair failures*. The mathematical arguments and the definitions of the computations are in the paper. All finite inputs are generated from vertex and edge labels. There are no external data, network calls, random choices or precomputed coefficient tables.

## Primary calculation

Run these commands in the directory containing `witnesses.py`. They require Python 3.10 or later, with the standard library. Preserve the `paper/` subdirectory. Do not disable assertions.

```sh
python -IB witnesses.py
python -IB small.py
python -IB paper/audit.py --compare
python -IB paper/certificate.py
```

- Sections 6–9 use six successful deletion sets, eight exceptional budgets and the fatal pair counts 38, 56, 41 against lower bounds 43, 61, 42. The explicit rival graphs cover the strict and tied exponent tests.
- At six vertices the 20, 14, 9 classes include the three winners. The two counting methods compare connected deletion states and the multilinear expansion on surviving edges. The additional labelled check keeps all 4,945, 2,997, 1,365 connected graphs at those budgets. Exactly 10, 60, 90 labellings tie the indicated optima. It checks the entire set of ties using permutations.
- In Section 10 the positive supports of the five coefficient differences are 1, 1–6, 2–20, 2–46, 3–87. The least positive entries are 1, 1, 8, 3, 8. The primary calculation uses partition inversion. The direct Boolean transform is available below.
- Section 12 uses exact fractions for orders 9 through 31. The rooted recursion and the forced-forest calculation in `tree_bounds.py` agree on all 69 rational values. Displayed decimals are for convenience only. All 23 inequalities are checked before rounding. The least margin is 45027997/50331648 at order nine.

## Additional checks

```sh
python -IB paper/atlas.py
```

This generates all 994 connected isomorphism classes of orders 3–7. It compares the predicted class list, the two endpoint orders and all coefficients. No uniform maximum occurs at 6 vertices with 12 edges or at 7 vertices with 10–18 edges.

With a C++17 compiler supporting the GNU bit operations in `subsets.cpp`, the following commands also test every small missing-edge polynomial by Boolean inversion and the tightest tree bound by direct enumeration. The Boolean transform uses about 256 MiB for its largest array. The commands write into a new temporary directory.

```sh
set -eu
tmpdir=$(mktemp -d)
g++ -std=c++17 -O2 -Wall -Wextra paper/subsets.cpp -o "$tmpdir/subsets"
for n in 4 5 6 7 8
do
  "$tmpdir/subsets" "$n" > "$tmpdir/s$n.json"
done
python -IB paper/certificate.py --subsets "$tmpdir"
g++ -std=c++17 -O2 -Wall -Wextra paper/nine.cpp -o "$tmpdir/nine"
"$tmpdir/nine"
```

The last command checks 4,782,969 Prüfer words. With denominator 8,589,934,592 the numerators of the two tree sums and the second host's correction are 2,040,326,914,048, 2,110,010,032,128 and 69,748,132,416. The forced-forest and direct enumerations provide separate checks within the project.

## Typesetting

In the folder containing `Classification.tex`, run the following commands using a full TeX Live installation. All graphics and references are in the source.

```sh
pdflatex -interaction=nonstopmode -halt-on-error Classification.tex
pdflatex -interaction=nonstopmode -halt-on-error Classification.tex
```

The distribution was checked on Linux with Python 3.12.14, GCC 14.2.0 and pdfTeX 1.40.26. The calculations use exact integers and rationals. They do not establish novelty or replace a review of the general arguments.
