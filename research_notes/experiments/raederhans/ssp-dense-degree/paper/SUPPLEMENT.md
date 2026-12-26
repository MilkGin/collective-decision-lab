# Supplement to The minimum degree of dense output for optimal explicit second-order SSP Runge–Kutta methods

The manuscript and its LaTeX source are in the paper directory. Run the commands below from the directory containing certificates.json. The complete verification of Table 1 needs only Python 3.10 or later. It uses no solver, network connection, benchmark data or randomness.

## 1. Reproduce the two exact checks

~~~sh
python -I -B verify.py
python -I -B review/crosscheck.py
~~~

Each command should finish successfully. The original check prints the degree, the full interval of stage counts, the maximum subdivision depth and the integer part of the dual margin ratio. The second check reconstructs the RK polynomials independently, applies Sturm root counting and bounds the dual residual by Parseval's identity. It prints 22 pairs and 1,039 interval tests. Across all degrees the largest Bernstein subdivision depth is 16. The smallest ratio floors are 2 and 4, respectively. They occur at degree 18, with the failure certificate at $n=65$, or 66 stages.

The analytic quadratic classification starts the table. Each subsequent pair at degree $d$ proves feasibility up to $s=n_d+1$ and impossibility from $s=n_d+2$ onward. Monotonicity gives each intermediate row. The final pair proves feasibility at 104 stages and rules out degree 24 at 105 stages. It does not certify the minimum at 105 stages.

## 2. Data layout

The UTF-8 JSON array alternates feasible and infeasible records for $d=3,\ldots,24$. All numbers are integers. Here $n=s-1$.

- A feasible record contains n, d, scale and upper. Divide each entry of upper by the common positive scale. Rows $j=1,\ldots,n-1$ contain the coefficients of $c_j$ in the shifted first-kind Chebyshev basis, in increasing order $k=0,\ldots,d-3$. Recover $q_j$ and $b_i$ by Sections 5.3 and 2 of the paper. The first verifier checks $c_j,A,B,P$ by interval subdivision. The second checks the original order equations, endpoint weights, all adjacent weight differences including the final weight, and $1-nb_1$.
- An infeasible record contains n, d, den and lower. Each triple $[r,u,w]$ contributes the test indexed by $r$ at $x=u/\mathrm{den}$ with positive integer multiplier $w$. Row indices $1$ through $n-1$ refer to $c_j$ in order. The three remaining indices $n,n+1,n+2$ refer to $A,B,P$ respectively. Add the tests and bound the residual as in Section 5.4. A zero residual requires only a strictly negative constant term. The first verifier prints infinite for the ratio in that case.

If a check raises an exception, the corresponding proof has not been verified. A failed positivity test need not imply a negative value. For example, the second checker intentionally rejects a polynomial with an interior double root even if it is nonnegative.

## 3. Evaluate the formulas

~~~sh
python -I -B weights.py 5 1/2
python -I -B weights.py 100 1/2
python -I -B weights.py 128 1/2 --spectral
python -I -B check_examples.py
~~~

The output gives the one-based stage index and its weight. The default mode uses exact rational arithmetic for $2\le s\le104$. It applies the hypergeometric reduction of Proposition 3 if a boundary certificate uses more stages than requested. For five stages at the midpoint the weights are $7/30,13/120,13/120,1/40,1/40$. The optional spectral mode uses the general path construction and floating-point arithmetic. It need not minimize the degree at finite $s$. The separate binomial construction gives the other branch of the upper bound in Theorem 1.

The example checks cover 515 rational cases, 3,531 floating-point cases with tolerance $10^{-10}$ and four negative controls. They complement the exact verifiers.

## 4. Optional search and adversarial tests

The exact verification does not need this step. In an empty working directory with the script path adjusted as necessary, the following example searches for the two sides of the degree-five threshold.

~~~sh
python /path/to/search.py 9,5 10,5
~~~

The command-line arguments specify $n,d$ and an optional initial grid parameter. The script writes one JSON file per candidate and refuses to overwrite existing files. It maximizes a common lower margin in a finite linear program and adds tests near offending local minima. Early records in the archive also used fixed grids of varying densities. Different runs may select different valid witnesses. Accept a new record only after checking it with the corresponding exact procedure.

The separate command below verifies the symbolic shift identities, supplies an inadmissibly short path as a negative control, and checks valid path instances using a discrete sine transform.

~~~sh
python -I -B review/falsify.py
~~~

The optional programs were tested with Python 3.12.10, NumPy 2.4.6, SciPy 1.17.1 and SymPy 1.14.0. The numerical sweep covers 354 sizes and 60,485 points, up to $n=10^6$. Its minimum observed slack is about $10^{-6}$. These samples do not prove the inequalities in Theorem 1.

## 5. Typeset the manuscript

In the paper directory, use a standard TeX installation with pdfLaTeX, Latin Modern, AMS packages, booktabs, geometry, xcolor and hyperref. Run the following command twice, or repeat until cross-references stabilize.

~~~sh
pdflatex -no-shell-escape -halt-on-error minimum-degree.tex
~~~

All references are included in the source. No bibliography processor or external figure is needed.
