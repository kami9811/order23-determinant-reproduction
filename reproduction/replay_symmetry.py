"""Replay the symmetry censuses and regenerate the final factorization checks."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise SystemExit('Run without -O so verification assertions are active.')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with ZipFile(HERE / 'symmetry-evidence.zip') as archive:
            archive.extractall(root)
        for line in (root / 'SHA256.txt').read_text().splitlines():
            expected, name = line.split(maxsplit=1)
            assert sha256((root / name).read_bytes()).hexdigest() == expected, name
        with ZipFile(HERE / 'symmetry-addendum.zip') as archive:
            assert archive.testzip() is None
            archive.extractall(root)
        threshold = root / 'threshold/row_bounds'
        for script in ('verify_structure.py', 'verify_two.py'):
            subprocess.run([sys.executable, '-B', script], cwd=threshold, check=True)
        summary = json.loads((threshold / 'two_pair_summary.json').read_text())
        assert summary['completed_types'] == 16 and summary['completed_square_count'] == 261

        ext = root / 'extension_2041'
        for script in ('klein_census.py', 'verify_record_factors.py',
                       'quarter_spectra.py', 'quarter_census.py'):
            subprocess.run([sys.executable, '-B', script], cwd=ext, check=True)
        bins = {}
        for name in ('seven-triple-spectra', 'seven-triple-phases'):
            executable = root / name
            source = ext / (name.replace('-', '_') + '.cpp')
            subprocess.run(['c++', '-std=c++17', '-O3', source, '-o', executable], check=True)
            bins[name] = executable
        census = ext / 'seven_census_reconcile.py'
        text = census.read_text()
        for name, executable in bins.items():
            text = text.replace('"/private/tmp/dca-' + name + '"', repr(str(executable)))
        census.write_text(text)
        subprocess.run([sys.executable, '-B', census, '1', '2', '3', '4', '5',
                        '--require-complete'], cwd=ext, check=True)
        third = json.loads((ext / 'seven-classified-3/census.json').read_text())
        assert third['determinant_and_class'] == {
            f'662671875|{case}': 16 for case in [0, 1, 2, 9, 10, 13]
        }
        print('Symmetry census, prime-three final factorization, and cyclic-four sieve verified.')


if __name__ == '__main__':
    main()
