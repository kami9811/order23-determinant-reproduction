"""Reconstruct each stored catalog from the sign factors and check the fixed witness."""
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
# One-based leaf numbers in the order printed by projective_completion.cpp.
LEAVES = (13, 6, 30, 10, 9, 4, 2, 7, 1, 5, 28, 3, 8, 16)


def normalize(rows):
    if any(len(row) != 23 for row in rows) or len(rows) != 23:
        raise ValueError("Expected a square matrix of order 23")
    even = [[-x for x in row] if row.count(-1) % 2 else row for row in rows]
    flips = [(-1) ** (col.count(-1) % 2) for col in zip(*even)]
    return ["".join("+" if x * s == 1 else "-" for x, s in zip(row, flips)) for row in even]


def main():
    with ZipFile(ROOT / "symmetry-evidence.zip") as evidence:
        path = "extension_2041/record-factor-source/sixhour_20261128/ternary-corner/"
        factors = evidence.read(path + "record-factors.txt").decode().splitlines()
        gram = list(map(int, evidence.read(path + "known-gram.txt").split()[3:]))
    if len(factors) != 60 or len(gram) != 23**2:
        raise ValueError("Unexpected factor census or Gram dimension")
    blocks = []
    for label, leaf in enumerate(LEAVES, 1):
        masks = list(map(int, factors[leaf - 1].split()))
        rows = [[1 - 2 * ((word >> i) & 1) for word in masks] for i in range(23)]
        if [sum(a*b for a, b in zip(row, other)) for row in rows for other in rows] != gram:
            raise ValueError(f"Gram mismatch at leaf {leaf}")
        blocks.append([f"Design {label:02d} | factor {leaf}", *normalize(rows)])
    header = "Representatives from projective sign factorization of the order-23 record Gram."
    catalog = (header + "\n\n" + "\n\n".join("\n".join(block) for block in blocks) + "\n").encode()
    for archive, subpath in (("symmetry-evidence", "evidence"), ("rectangular-source", "maxdet23"),
                             ("rank22-spectrum", "maxdet23")):
        with ZipFile(ROOT / (archive + ".zip")) as z:
            if z.read(subpath + "/record23_catalog.txt") != catalog:
                raise ValueError(f"Catalog mismatch in {archive}")
    with ZipFile(ROOT / "symmetry-source.zip") as z:
        control = z.read("threshold/record-factor-control.txt").decode().splitlines()
    if control != blocks[0][1:]:
        raise ValueError("Prime-action control differs from the first generated representative")
    print("All three copies of the 14-class catalog and the prime-action witness match the factor output.")


if __name__ == "__main__":
    main()
