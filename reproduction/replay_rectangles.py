"""Rebuild the rank-19–21 optima or rerun the sharp rank-22 extension search."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MAXIMUM = {
    19: 608_000_000_000_000,
    20: 3_262_500_000_000_000,
    21: 17_508_636_474_609_375,
}
EQUALITY = {
    19: (1, 3, 3, 3, 3, 3, 3),
    20: (3, 3, 3, 3, 4, 4),
    21: (2, 3, 4, 4, 4, 4),
}
STATES = {'size', 'pivot', 'clique'}


def compile_cpp(source, executable, *defines):
    subprocess.run(['c++', '-O3', '-std=c++17', *defines,
                    source, '-o', executable], check=True)


def matrix(rows):
    assert all(len(row) == 23 and set(row) <= {'+', '-'} for row in rows)
    return [[1 if entry == '+' else -1 for entry in row] for row in rows]


def gram(rows):
    return [[sum(x * y for x, y in zip(a, b)) for b in rows] for a in rows]


def closure(source, scratch, rank):
    from reverse_trials import code_labels
    from weighing_grams import scores

    target = MAXIMUM[rank]
    assert 20 * scores(23, rank - 1)[0][0] < 4 * target
    assert (23**2 - 11**2) * scores(23, rank - 2)[0][0] < 16 * target
    cases = [(h, shape) for h, shape in scores(23, rank) if h >= target]
    data = scratch / f'partition-{rank}.txt'
    with data.open('w') as stream:
        for h, shape in cases:
            key = code_labels([j for j, size in enumerate(shape) for _ in range(size)])
            print(h, key, file=stream)
    executable = scratch / f'closure-{rank}'
    compile_cpp(source / 'rectangular_closure.cpp', executable,
                f'-DMAXDET_RECTANGULAR_RANK={rank}')
    out = subprocess.check_output([executable, data, str(target - 1)], text=True)
    assert int(out.split()[0]) == len(cases)
    assert [shape for h, shape in cases if h == target] == [EQUALITY[rank]]
    return [shape for h, shape in cases if h > target]


def rank19(source, scratch, shapes, workers):
    import quaternary_tables

    assert shapes == [(2, 2, 3, 3, 3, 3, 3)]
    quaternary_tables.run(shapes[0], 'quaternary-replay')
    root = source / 'quaternary-replay'
    cases = json.loads((root / 'setup.json').read_text())['first_observations']
    assert len(cases) == 62
    executable = scratch / 'quaternary'
    compile_cpp(source / 'quaternary_factor.cpp', executable)

    def check(case):
        folder = root / str(case['first_mask'])
        anchors = (folder / 'anchors.txt').read_text()
        expected = {int(line.split()[0]) for line in anchors.splitlines()}
        assert len(expected) == case['unconditioned_second_orbits']
        run = subprocess.run([executable, folder, '30000', '10000000'],
                             input=anchors, text=True, capture_output=True, check=True)
        active = None
        seen = set()
        count = 0
        for line in run.stdout.splitlines():
            row = line.split()
            if row[0] == 'start':
                assert active is None
                active = int(row[1])
                assert active in expected - seen
                predicted = int(row[-1])
                visited = 0
            elif row[0] == 'end':
                assert active == int(row[1]) and predicted == visited == int(row[-1])
                seen.add(active)
                active = None
            else:
                assert active == int(row[0]) and row[4] in STATES, line
                count += 1
                visited += 1
        assert active is None and seen == expected
        return len(seen), count

    with ThreadPoolExecutor(max_workers=workers) as pool:
        totals = [sum(values) for values in zip(*pool.map(check, cases))]
    assert totals == [19_946, 1_015_606]
    print('Rank 19: 62 first-column orbits, 19,946 second and 1,015,606 third cases')


def rank20(source, scratch, shapes, workers):
    import ternary_forms

    assert len(shapes) == 5
    executable = scratch / 'ternary'
    compile_cpp(source / 'ternary_basis.cpp', executable, '-DMAXDET_TERNARY_PIVOT',
                '-DMAXDET_TERNARY_JACOBI', '-DMAXDET_TERNARY_FOURTH')

    def check(shape):
        ternary_forms.run(shape)
        folder = ternary_forms.BASE / ''.join(map(str, shape))
        (folder / 'groups.txt').write_text(' '.join(map(str, shape)) + '\n')
        anchors = json.loads((folder / 'pair-counts.json').read_text())['anchors']
        expected = {(a, *map(int, row.split())) for a, _, _ in anchors
                    for row in (folder / f'pairs-{a}.txt').read_text().splitlines()}
        out = subprocess.check_output([executable, folder, '1', '0', '30000', '10000000'],
                                      text=True).splitlines()
        assert out.pop() == f'complete {len(anchors)}'
        seen = set()
        for line in out:
            row = line.split()
            pair = tuple(map(int, row[:3]))
            assert row[4] in STATES and pair not in seen, line
            seen.add(pair)
        assert seen == expected
        return len(seen)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        assert sum(pool.map(check, shapes)) == 38_252
    print('Rank 20: all 38,252 anchor pairs excluded')


def rank21(source, scratch, shapes):
    import codim_two_pairs as pairs
    from codim_two import local_class, survivors
    from codim_two_domains import domains, moments

    assert len(shapes) == 7
    executable = scratch / 'columns'
    compile_cpp(source / 'codim_two_columns.cpp', executable)
    pairs.EXE = str(executable)
    import codim_two_domains
    codim_two_domains.EXE = str(executable)
    reasons = Counter()
    for shape in shapes:
        g, score, local, _, candidates = survivors(shape)
        if any(local[p] and local_class(-score, p) == (0, 1 if p == 2 else 0)
               for p in local):
            reasons['local'] += 1
            continue
        from reverse_trials import code_labels
        key = code_labels([i for i, size in enumerate(shape) for _ in range(size)])
        checks = pairs.pairs(g, key, score, [(a, v) for a, _, v in candidates])
        if all(item['status'] != 'open' for item in checks.values()):
            reasons['moments'] += 1
            continue
        entry = {'sizes': shape, 'information': score,
                 'admissible': [{'mask': a, 'minor': v} for a, _, v in candidates]}
        domain_gram, _, scores, table = domains(entry, 0)
        active = set(scores)
        sizes = []
        while active:
            sizes.append(len(active))
            excluded = set()
            for a in active:
                if not scores[a]:
                    continue
                groups, rows = table[a]
                selected = [(m, v) for m, v, t in rows if t in active]
                if moments(domain_gram, a, scores[a], groups, selected) != 'open':
                    excluded.add(a)
            assert excluded
            active -= excluded
        assert sizes == [68, 24, 6]
        reasons['domains'] += 1
    assert reasons == {'local': 4, 'moments': 2, 'domains': 1}
    print('Rank 21: seven higher information matrices excluded')


def extension(source):
    from equality_lifts import run
    from search23 import determinant

    (source / "rectangular91").mkdir(exist_ok=True)
    result = run(625_000_001, False, [1, 2])
    expected = {1: {'excluded': 37, 'excluded_moments': 58, 'excluded_compatible': 12},
                2: {'excluded': 3, 'excluded_moments': 10}}
    for kind in expected:
        actual = Counter(item['status'] for key, item in result.items()
                         if int(key.split()[0]) == kind)
        assert actual == expected[kind]
    cert = json.loads((source / 'border625/verified-witness.json').read_text())
    x = matrix(cert['matrix'])
    assert len(x) == 23 and abs(determinant(x)) == 625_000_000 * 2**22
    assert determinant(gram(x[:-1])) == 91_552_734_375_000_000 * 4**21
    cols = list(zip(*x))
    assert determinant(gram(cols[1:])) == 91_552_734_375_000_000 * 4**21
    cofactors = [
        abs(determinant([[v for i, v in enumerate(row) if i != j] for row in x[:-1]]))
        for j in range(23)
    ]
    assert Counter(cofactors) == {k * 39_062_500 * 2**21: v
                                  for k, v in [(1, 18), (2, 2), (3, 2), (4, 1)]}
    print('Rank-22 extension: 120 exclusions and an exact witness at 625,000,000')


def main():
    if not __debug__:
        raise SystemExit('Run without -O so verification assertions are active.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=['19', '20', '21', 'extension', 'all'])
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        with ZipFile(HERE / 'rectangular-source.zip') as archive:
            assert archive.testzip() is None
            archive.extractall(scratch)
        source = scratch / 'maxdet23/sixhour_20261128'
        sys.path[:0] = [str(source), str(source.parent / 'row_bounds'), str(source.parent)]
        if args.case in {'extension', 'all'}:
            extension(source)
        if args.case != 'extension':
            from codim_two_certificate import components
            from search23 import determinant

            witnesses = json.loads((source / 'rank-witnesses.json').read_text())
            for rank in ([19, 20, 21] if args.case == 'all' else [int(args.case)]):
                rows = matrix(witnesses[str(rank)])
                assert len(rows) == rank
                rows = [row if row.count(-1) % 2 == 0 else [-value for value in row]
                        for row in rows]
                information = gram(rows)
                assert tuple(components(information)) == EQUALITY[rank]
                assert determinant(information) == MAXIMUM[rank] * 4**(rank - 1)
                shapes = closure(source, scratch, rank)
                if rank == 19:
                    rank19(source, scratch, shapes, args.workers)
                elif rank == 20:
                    rank20(source, scratch, shapes, args.workers)
                else:
                    rank21(source, scratch, shapes)


if __name__ == '__main__':
    main()
