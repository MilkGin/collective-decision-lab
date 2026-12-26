"""Reconstruct mixed coefficients by signed partition elimination."""
import argparse
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
Solver = runpy.run_path(str(HERE.parent/'finite/packed_crossings.py'))['PackedSolver']


def rebuild(n, memory):
    tables = []
    old = json.loads((HERE.parent/'finite'/f'n{n}.json').read_text())
    for key, missing in [('matching', ((0,1),(2,3))), ('adjacent', ((0,1),(0,2)))]:
        solver = Solver(n, missing, memory, bivariate=True, compact_digits=True)
        values, _ = solver.polynomial()
        stride = solver.shocks+1
        rows = [values[j:j+stride] for j in range(0,len(values),stride)]
        assert len(rows) == solver.m+1 and list(map(sum,zip(*rows))) == old[key]
        tables.append(rows)
    return tables


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sizes', nargs='+', type=int, choices=range(8,15))
    parser.add_argument('--cache', type=int, default=100000)
    parser.add_argument('--export', type=Path, help='save each new table outside the archive')
    args = parser.parse_args()
    archive = json.loads((HERE/'coefficients.json').read_text())
    for n in args.sizes:
        new = rebuild(n,args.cache)
        if args.export:
            with (args.export / f'pack{n}.json').open('x') as stream:
                json.dump(new, stream)
        if str(n) in archive:
            assert new == archive[str(n)]
            print(f'n={n}: all mixed coefficients match')
        elif not args.export:
            raise SystemExit(f'No table for n={n}. Supply --export for a new computation.')
