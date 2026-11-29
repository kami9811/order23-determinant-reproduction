# Checking coverage of the symmetry theorem

Let $R=662\,671\,875$. The equivalence relation permits independent signed row and column permutations. The effective group fixes the two axes. The score of a square sign matrix is $|\det X|/2^{22}$. The manuscript gives the finite reduction and the [replay instructions](README.md) give the commands. This note explains what must hold at the boundaries between searches.

## Group actions and equality

Every finite group of order greater than two contains a cyclic subgroup of odd prime order, a cyclic subgroup of order four, or a Klein four subgroup. Indeed a 2-group with an element of order greater than two contains an element of order four, while a group of exponent two is abelian. The searches can therefore overlap. Their case counts must not be added to obtain a count of inequivalent matrices.

| Case | Domain generated before determinant exclusions | End test |
|---|---|---|
| Permutation of odd prime order $p\ge5$ | Each prime at most 23 and each possible number of $p$-cycles on both axes | Fourier determinant bounds and exact integer cyclic computations |
| Five transpositions | Four possible fixed-frame types on each axis, hence ten unordered pairs | Complete sign-row domains with both projection budgets |
| Order three | Five, six or seven triples on each axis | Exact Eisenstein Gram and phase tests |
| Seven triples | The constant triples form a bipartite graph of degrees one or two. Enumerate disjoint paths and even cycles with seven vertices on each side, then the fixed-ray colors and the two-by-two fixed corner. | Every interval of the resulting job list is covered, including uniform and mixed degree cases |
| Order four | Three, four or five four-cycles and, for each such count $t$, from zero to $\lfloor(23-4t)/2\rfloor$ two-cycles | Match the parity and Gaussian Gram determinants on both axes |
| Klein four | The row and column orbit counts exhaust the integer solutions in the manuscript. Equal character multiplicities, minimum motion and within-orbit restrictions leave 67 action pairs. | Regenerate Walsh profiles, fixed-mode signings and compatible literal Grams, restore row labels, and factor the surviving Gram |

Quotienting by coordinate permutations is safe only when the recovered candidate set still represents every original labeling. The Klein magnitude reduction keeps the largest available nonconstant determinant cap for each fixed-mode profile. A cap inherited from another labeling can introduce extra signings but cannot lower the bound on the original one. On jobs with further sign-permutation cuts, the verification checks that the group preserves each allowed Gram label and every conditional restriction used with it. The relaxed signing symmetry of action 19 does not fix the original character labels, so the classification restores all thirty row labelings. The final factorization uses side-preserving isomorphisms. The explicit transpose permutation on the fourteen classes is given in the manuscript.

## The exceptional correlation $+7$

On free indices the off-diagonal entries are $-1$ and 3. The two endpoints of $+7$ are protected. The score of an $n$-row Gram is its determinant divided by $4^{n-1}$. Write $s$ for the score of a candidate of order 23. Lowering free diagonal $i$ to 3 changes its score to $s-5h_i$, where $h_i$ is its deletion score. If any such value is nonpositive, every candidate with $s\ge R^2$ is covered by fully bordering a marked order-22 minor of score at least $R^2/5$. For the other candidates strict ascent by duplicating a free index ends at a root or at such a high-minor boundary. At a root, 3-edges between free indices join twins, so their components are cliques with constant links to the two marked indices. The root generator enumerates the partitions and the allowed links. All tests use $R^2-1$ as a strict integer cutoff when the intended comparison is $s\ge R^2$.

### Choice of a duplicated pair

Take two free indices joined by a 3-edge with different interactions $u,v$ to their common complementary submatrix $C$. Write $a\ge b$ for the two single-deletion scores and $m$ for the double-deletion score. Suppose all lowered diagonals are positive definite. Set

$$
 e=5(a+b)-25m-s,\qquad g=a-5m,\qquad
 \rho=\frac{e}{b-5m},\qquad P=10a-25m .
$$

Here $P$ is the score after duplicating the index left by the deletion of score $a$. To see what the quotients measure, put $U=u^\top C^{-1}u$, $V=v^\top C^{-1}v$, $W=u^\top C^{-1}v$. The two single scores are $m(23-U)/4$ and $m(23-V)/4$, and

$$
 16s/m=(23-U)(23-V)-(3-W)^2.
$$

Substitution and a rank-one inverse give $e/[m(3-V)/4]=(u-v)^\top(C-vv^\top/3)^{-1}(u-v)/4$. Interchanging $u,v$ gives the other quotient. Both are nonnegative and are positive for a nontwin pair. Bordering a positive definite matrix and extending the vector in an inverse quadratic form adds a nonnegative squared residual divided by its Schur complement. Thus both quotients, and their maximum $\rho$, can only grow under positive extension. A pair with an invalid pivot in a smaller bound calculation supplies no positive lower bound.

Because $s>5a$, one has $\rho<5$, and direct subtraction gives

$$
 P-s-g\rho=(a-b)(5-\rho)\ge0 .
$$

For ascent choose a nontwin edge with maximal $\rho$ in the child. Its $\rho$ dominates all valid pair lower bounds in the core. Therefore $s\le P-g\rho_{\rm core}$, where the core lower bound is the largest tested value for an existing edge. The C++ kernel rounds these lower bounds **down** in units of $1/1024$. Recovering a child through one maximizing edge suffices. The high-minor boundary is bordered without this orientation test.

### Bounding the number of edits

Let $H$ be the order-22 core of score $h$, $K=4hH^{-1}$, and $y$ the index being duplicated. Now $m=K_{yy}$ and $g=h-5m$. For the new border let $\delta$ be its changes to the ordinary 0/1 adjacency vector of that twin, and set $t=(K\delta)_y,\ z=\delta^\top K\delta$. The border determinant is $s=P-z+10t$, with $P=5h+5g$. The larger-deletion orientation gives $sm+(g+t)^2\le h^2$ by the two-deletion determinant identity. Combining the two formulas gives

$$
 h(P-s)\ge gz+5t^2 .
$$

For $k\ge2$ edited positions, Cauchy--Schwarz gives $z/h\ge4k^2/(\delta^\top H\delta)$. The denominator is at most $23k+3k(k-1)+8$, including a possible marked pair. Hence $P-s\ge4kg/(24+3k)$. The ordinary core has the sharper denominator $20+3k$.

For one edit the calculation uses $P-s\ge 3g/17$. The following stronger rational bound holds whenever $s\ge R^2$. For the full Gram the trace is 529 and
$69((529-69)/22)^{22}<4^{22}R^2$, so every eigenvalue is less than 69 by arithmetic--geometric mean. On $0<x\le3$, $\log x\le x-1-(x-1)^2/5$ (check the derivative and the two endpoints $1,3$). Apply this inequality to the eigenvalues divided by 23. Using $23^{23}/(4^{22}R^2)<65/24<\exp(1)$ gives $\sum(\lambda-23)^2<2645$ and the integer $\sum_{i<j}(G_{ij}^2-1)/8\le133$.

Delete the edited position from $H$, leaving a 21-row matrix $A$ and connection vector $v$. If $v$ contains an entry of absolute value at least 3, then $v^\top A^{-1}v\ge29/69$. Otherwise $v=-\mathbf1$. Since $\mathbf1^\top A\mathbf1\le63+8\cdot133$, Cauchy--Schwarz gives $v^\top A^{-1}v\ge441/(63+8\cdot133)$. In either case the inverse diagonal formula gives $4(H^{-1})_{ii}\ge23/130>3/17$. This also justifies the one-edit cutoff for the direct inclusive traversal. The zero-edit case is a twin, which supplies no strict ascent.

### Closure and sign tests

A complete queue satisfies three independent bookkeeping checks. The number of expanded cores equals the number discovered, each committed core occupies 32 bytes in the binary journal, and the listed square scores agree with the final square count. Compare the full sorted pairs (squared score, graph key) with the baseline and report both directions of any difference. Counts alone do not establish set equality. Each fresh square is also tested directly for rational equivalence and sign factorization. Admissibility of the pruning rules follows from the preceding inequalities.
