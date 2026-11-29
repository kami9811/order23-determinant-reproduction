# Symmetry and optimal subdesigns at the order-23 determinant record

**Yuta Kawakami** · Reproducibility materials for preprint version 1.

Start in [reproduction](reproduction/README.md). Use Python 3.10 or newer with NumPy and a C++17 compiler. After changing into that directory, run the following:

```sh
python3 check_record_catalog.py
python3 replay_symmetry.py
python3 replay_rectangles.py extension
```

The first two commands check the construction of the fourteen class representatives and rerun the symmetry checks. The third checks the sharp square-extension bound of 625,000,000. The [complete replay instructions](reproduction/README.md) cover ranks 19–22 and the long symmetry searches, with [coverage arguments](reproduction/SYMMETRY.md) and [measured resources and expected outputs](reproduction/VERIFICATION.md). [Data provenance](reproduction/PROVENANCE.md) describes how the record representatives were generated and identifies the prior results.
