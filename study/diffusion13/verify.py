"""Re-run the four checks in isolation and compare against the archived results."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

if sys.version_info < (3,10):
    raise SystemExit("Please use Python 3.10 or later.")
if not __debug__:
    raise SystemExit("Assertions are required. Run without -O.")

base = Path(__file__).resolve().parent
scripts = ('check.py', 'upper.py', 'leading.py', 'paired.py')
with tempfile.TemporaryDirectory(prefix="diffusion-tree-") as td:
    work = Path(td)
    shutil.copytree(base / 'code', work / 'code', ignore=shutil.ignore_patterns('__pycache__'))
    for script in scripts:
        t0 = time.perf_counter()
        print('Running', script, flush=True)
        subprocess.run([sys.executable, '-B', str(work / 'code' / script)], cwd=work, check=True)
        print('Passed', script, 'in %.1f seconds' % (time.perf_counter()-t0), flush=True)
    def outputs(r):
        # Only normalize CRLF versus LF. Fraction and integer strings must match.
        return {f.name:f.read_bytes().replace(b'\r\n', b'\n') for f in (r/'results').iterdir() if f.suffix in {'.csv','.json'}}
    old,new = outputs(base),outputs(work)
    assert len(old)==7,sorted(old)
    if old != new:
        raise AssertionError(sorted(name for name in old.keys() | new.keys() if old.get(name)!=new.get(name)))
    print('Verified all seven archived CSV and JSON files. The originals are unchanged.')
