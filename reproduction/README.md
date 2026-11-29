# Finite enumeration supplement

Use Python 3.10 or newer, NumPy, and a C++17 compiler with signed
128-bit integers. Keep assertions enabled. Apple Clang was used for the
verification. All commands write transient files to disposable locations.

Check the origin and file contents of the record representatives with
`python3 check_record_catalog.py`. The [provenance note](PROVENANCE.md)
describes their construction and the references for the earlier record.

## Rectangular results

From this directory, run:

```sh
python3 replay_rectangles.py all
```

The argument can also be 19, 20, 21, or extension. The archive
rectangular-source.zip supplies source and witnesses. The command generates
the high Gram partition list, verifies its closure, builds the local
arithmetic and column-orbit inputs, recomputes sign-factorization exclusions,
and checks the attaining sign matrices. The square extension starts with
empty decisions and checks a square attaining 625,000,000 on both deletion
axes.

For the rank-22 information optimum and second level, extract
rank22-spectrum.zip and run python3 reproduce.py in the extracted directory.
That archive generates the 8,118 candidate Grams from 199 partition roots,
checks closure across 10,256 distinct deletions, and scans the full
projective sign cube for each candidate. It compares a direct and a
compressed sign-direction enumeration. Compilation uses undefined-behavior
sanitizer, so this run is longer than the others.

## Symmetry and record-level Gram reduction

[The coverage argument](SYMMETRY.md) identifies the exhaustive domains, the admissible pruning inequalities and the checks that restore coordinate labelings.

Run python3 replay_symmetry.py with both symmetry archives in this directory.
This rechecks the small-corner bounds and the ledger for the sixteen
two-exception types, reconstructs the 14 classes by independent factorization
of the record Gram, reconciles the Klein-four ledger, reruns the order-four
spectral check, and reruns the spectral and phase tests for the five mixed
seven-cycle families from their recorded centers.

The archives also contain the case proof notes, original kernels and
outputs. The raw large search stages are useful when auditing the
baseline coverage. For the correlation-7 reduction, the threshold
directory in symmetry-addendum.zip includes the candidate and decision
ledgers, the equality-scan code, and the 46 extra equality cores. The
two large prefix and tail journals are retained separately and can be
requested from the author. Use the paths printed by certify_plus_equality.py
under threshold/sixhour_20261128. The commands below regenerate those centers and all fixed-mode signings from the finite input domains.

### Regenerating the symmetry search inputs

Run from this directory with all three symmetry ZIP files beside
`replay_coverage.py`. Give each stage its own new output directory.
The output parent must have enough free space for the enumeration journals.
For example:

```sh
# Run in a shell from the extracted reproduction directory.
audit_root="$(mktemp -d)"
for stage in primes small seven quarter klein klein-signs corners transpose plus7
do
    python3 -B replay_coverage.py "$stage" "$audit_root/$stage" --workers 4 > "$audit_root/$stage.log" 2>&1 || exit 1
done
```

| Stage | Starting domain and comparison |
|---|---|
| `transpose` | Transpose each catalog representative and compare with all fourteen representatives under independent row and column permutations after sign normalization. |
| `corners` | Regenerate all sixteen two-exception root lists, close each list under the inverse step, and recompute the sign decisions. Compare the roots and the keyed normalized square candidates for each corner. |
| `plus7` | Generate the marked partition roots and high 22-row deletions at the inclusive threshold. Traverse from those seeds and test each resulting square Gram. The archived large traversal journals are unnecessary for this route. |
| `primes` | Recompute the prime-action bounds and the five-cycle weight classes. |
| `small` | Enumerate five-transposition frames and five- and six-triple character blocks. |
| `seven` | Regenerate the seven-triple orbit patterns and trace bounds, then enumerate fixed blocks, spectra and phases. |
| `quarter` | Rebuild Gaussian, real and fixed-character profiles for the twelve cyclic order-four action types. |
| `klein` | Regenerate the Klein-four actions, Walsh inputs and canonical fixed-mode profiles. The signing census reads archived decisions at this stage. |
| `klein-signs` | Starting at the 2,513 canonical profiles, regenerate signing inputs, projection bounds, applicable Gram and energy filters, then enumerate signings and restore the surviving labelings. |

Each stage requires an unused output directory. The example stops on the first
failed assertion or subprocess. To repeat one stage, give it a fresh directory.
The square-Gram comparison uses both the exact score and the marked graph key.
The five mixed seven-triple comparisons also retain the instance labels from
before spectral and phase tests. The [verification record](VERIFICATION.md)
lists the observed results.
