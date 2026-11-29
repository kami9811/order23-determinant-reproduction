# Reproduction results

The two rectangular replays were run from fresh extracted source archives
with Apple Clang and Python 3.12. All exclusions are recomputed with exact
arithmetic. The recorded outcomes were as follows.

| Check | Result |
|---|---|
| Rank 19 | 62 first-column orbits, 19,946 second-column cases, 1,015,606 third-column cases |
| Rank 20 | 38,252 anchor pairs, all excluded |
| Rank 21 | Seven higher information matrices excluded, final domain sizes 68, 24, 6 and 0 |
| Rank 22 | 8,118 information matrices scanned across all 2,097,152 projective sign directions per candidate, two equality Grams and one runner-up Gram realized |
| Square completion of an optimal rank-22 design | 107 and 13 higher square-Gram candidates, all excluded, and a verified sign matrix with determinant score 625,000,000 |

## Symmetry classification

The full replay concluded on 29 November 2026 using Apple Clang 21.0.0, Python 3.12.14 and NumPy 2.3.5.

The complete search starts at the inclusive normalized determinant threshold $R=662{,}671{,}875$. The [coverage argument](SYMMETRY.md) specifies the mathematical reduction. The [stage commands](README.md) regenerate the candidate domains, test their survivors, and compare them with the archived outputs. The [machine-readable report](symmetry-replay.json) includes counts by case and SHA-256 digests for keyed comparisons. All equality classes below use independent signed row and column permutations, with transposition tested separately.

| Domain | What was regenerated | Result |
|---|---|---|
| Two exceptional pairs | Root lists, reverse queues, and signed-factor decisions for all 16 marked corners | 3,080,784 Grams and 261 square candidates. Local quadratic-form obstructions excluded 171, sign-column searches excluded 87, and column moments excluded 3. Root lists and keyed decisions agree in all 16 cases. |
| One correlation $+7$ | 17,376 order-23 marked partition roots and 46 high order-22 minors, including regeneration of the pair-conditioned order-21 bound. The new traversal used $R^2-1$ throughout as the strict integer cutoff. | All 23,968,680 discovered core keys were expanded. The 4,679 square candidates all exceed $R^2$. Every pair of squared determinant and marked graph key matches the earlier list. A fresh sign test excludes 3,710 by local quadratic-form obstructions, 961 by sign-column searches, and 8 by column moments. |
| Odd prime orders at least five | Character bounds, five-cycle weight classes, and independent integer cyclic checks at orders 7 and 11 | Largest normalized determinant 641,965,597. |
| Five transpositions | All 10 unordered frame pairs, each through the last set in its generated domain | No matrix at the record. The report gives the final set count for each pair. A recorded leaf score is conditional on the preceding threshold cuts. |
| Order three with five or six triples | Five-triple frame determinants and final signings, together with six-triple frames, fixed blocks and spectra | Five triples gave 153,512 leaves below the record. For six triples, 250,327,072 real centers gave 8,984 retained records, 8,344 distinct inputs and 132 canonical spectral cases; none survived. |
| Order three with seven triples | All 172,908 support, ray and fixed-corner jobs, including both uniform endpoints. The five mixed families $j=1,\ldots,5$ were compared with 638 contiguous historical intervals, using all 100 integers in each labeled record. | The $j=3$ phase output reconstructs 96 labeled matrices, all at $R$, in six of the catalog classes. The other families give none. |
| Cyclic order four | All 12 cycle types and 5,535 fixed-mode signing jobs | The final 103 candidates split as 36, 45 and 22 across $(4,2),(5,0),(5,1)$. None survives the two-axis spectral check. |
| Klein four | 116 starting module pairs, 67 admissible actions, 2,513 canonical fixed-mode signing jobs. The generated signing inputs, applicable filters, and surviving sign records were compared with the baseline. | Three jobs retained 64, 20 and 2,160 signings. After restoring labels, 384 and 2,160 square Grams in the two positive actions all match the same record Gram. |

### Computing resources

The full audit used a 12-core Apple M6 with 32 GiB of installed memory, running macOS 27.0.1 (arm64). The elapsed times below come from the creation and final-write timestamps of the stage logs or outputs. The jobs overlapped. These intervals are wall times for that run and should be read individually.

| Computation | Observed elapsed time |
|---|---:|
| Inclusive $+7$ traversal, from opening the core journal to closing the queue | 62 min |
| Cyclic order-four replay, including the final spectral check | 22 min |
| Seven-triple sweep over all 172,908 jobs | 80 min |
| All 2,513 Klein-four signing problems and final catalog checks | 82 min |
| Klein-four signing kernel for action 1, profile 8, included in the previous row | 77 min |

The following separate measurements used the macOS utility `/usr/bin/time -l` around each C++ executable. The memory column is the maximum resident set size of that process. The first row covers the whole closure, starting from the previously generated seeds and an empty queue. The other rows time individual searches within the indicated branches.

| Timed executable and inputs | Wall time | Maximum resident set size | Output checked |
|---|---:|---:|---|
| Inclusive $+7$ closure, eight workers, including queue creation and writes | 1936.26 s | 14,755,840,000 bytes (13.74 GiB) | All 23,968,680 keys expanded, core journal identical by SHA-256, all 4,679 squared-score and graph-key pairs matched |
| Seven-triple real-center kernel, mixed family 3, jobs $[0,180)$ | 14.58 s | 2,768,896 bytes (2.64 MiB) | All 104 labeled records matched after 5,145,988 centers |
| Klein-four forward signing kernel, action 19, profile 24 | 213.34 s | 24,363,008 bytes (23.23 MiB) | All 64 retained signings matched |
| Klein-four forward signing kernel, action 1, profile 8 (longest signing job in the full replay) | 3794.83 s | 34,177,024 bytes (32.59 MiB) | Exhausted the prescribed energy-constrained signings with no survivors |

The two runs also agreed on all 18,936,182,860 visited border nodes and all 540,633,996 above-threshold visits. The checkpoint field `kept` counts insertions into the periodically cleared, worker-local `fired` caches. The earlier run recorded 432,969,437 and the eight-worker run 436,890,401. The global core journal and the set of keyed square candidates agreed exactly. A separate sign-factor pass using the new square list and an empty decision file reproduced all 4,679 earlier exclusion records, including the obstruction data for each key.

The complete binary core journal occupies 766,997,760 bytes on disk. The eight-worker measurement excludes seed construction and the separate sign-factor tests. After running the documented `plus7` stage, its compiled kernel and seed file can be used to repeat this measurement. From that stage's output directory, run

```sh
profile_dir="$(mktemp -d)"
/usr/bin/time -l ./closure 439134013916015624 94328613281250000 "$profile_dir" 8 604800 < seeds/seeds.txt
```

The first integer is $R^2-1$. The final line of standard output gives the expanded count, discovered count and square count.

To repeat the longest signing job after the `klein-signs` stage, run the following in that stage's output directory. The last two inputs are the regenerated Gram and energy filters. The final standard-output line starts with `done 0`.

```sh
profile_dir="$(mktemp -d)"
energy=extension_2041/klein-energy-dc/1/job-8
/usr/bin/time -l ./forward-signs fresh-signs/job-1-8.txt "$profile_dir/solutions.txt" \
    fresh-signs/job-1-8.group "$energy.grams" "$energy.energy"
```

### Reconciling differences between traversals

The later Klein-four kernel prunes unsuccessful prefixes earlier. Its 37,832,654 terminal profiles compare with 103,974,665 in the earlier traversal. Both gave 773,542 feasible terminals, 15,224 above-threshold profiles and 14,185 emitted profiles. The emitted records agree for every action, and regeneration with the largest determinant cap for each canonical profile gives the same 2,513 signing jobs.

For seven triples with uniform degree one, the new trace-only screen retained 82 distinct complex inputs. They include all 78 that survived the earlier screening procedure, which also used a block determinant bound. None of the 82 passed the spectral test. In the five mixed families $j=1,\ldots,5$, the regenerated labeled sets agree in both directions with the baseline. Changing the sizes of disjoint job intervals leaves the original family and job labels intact.

### Equality classes

Independent sign factorization of the record Gram visited 1,063 nodes and returned 60 representatives of bases in its enumeration gauge. All have the specified Gram, and side-preserving isomorphism assigns them to exactly 14 pairwise inequivalent classes. Regenerating and checking commutation for the subgroups gives seven Klein-four subgroups in each class. Of the 98 subgroups, 84 correspond to job $(19,24)$ and 14 to $(38,79)$.

With catalog indices from 0 through 13, transposition acts by $(1\;2)(4\;5)(6\;7)(9\;10)$ and fixes the other six. The classification covers effective automorphism groups of order greater than two. The unrestricted maximum at order 23 remains open.

### Historical correlation-$+7$ journals

These files identify the older split traversal. The inclusive replay above generates its own binary queue from the packaged roots and the high-minor search.

| Historical path | Bytes | SHA-256 |
|---|---:|---|
| record-closure/cores.txt | 16,916,252,080 | 30b139d2c2785d2da95494cbb75a8702d976fb162c2aa5e435fbb19ae1dc0ea7 |
| record-fast-tail/extra-cores.txt | 1,932,568,885 | 73f91d61f913311094a8ee4b587a211ca7e423d4b99f5ba0fc145872c6291015a |
