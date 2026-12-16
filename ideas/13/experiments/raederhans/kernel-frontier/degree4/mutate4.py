"""Independent, source-level regression tests. Only edit temporary copies."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent


def modified_run(file, old, new, reason):
    with TemporaryDirectory() as folder:
        target = Path(folder)
        for name in ('dual.py', 'contact4.py', 'dtable.py'):
            s = (BASE/name).read_text(encoding='utf-8')
            if name == file:
                assert s.count(old)==1
                s = s.replace(old,new)
            (target/name).write_text(s,encoding='utf-8')
        proc = subprocess.run([sys.executable,'-B','-E','dual.py'],cwd=target,
                              capture_output=True,text=True,timeout=60)
        assert proc.returncode!=0 and proc.stderr.strip().endswith(
                'AssertionError: '+reason), (file,proc.stderr[-400:])
        print('PASS rejected:',reason)


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    # Bypass the two named offset fields and inject downstream mutations.
    modified_run('dual.py', 'return value - cap_twice(',
                 'return value + P//10**9 - cap_twice(', 'regular corner')
    modified_run('dual.py',
                 'h_numerator(f,u)//(P-3*u), up(h_numerator(g,v), P-3*v)',
                 'h_numerator(f,u)//(P-3*u)+P//10**6, up(h_numerator(g,v), P-3*v)+P//10**6',
                 'regular H enclosure')
    modified_run('dual.py','w[1] = h + SLOPE_NUM*',
                 'w[1] = h + P//10**6 + SLOPE_NUM*','central knot enclosure')
    modified_run('dtable.py','33846475, 0, 23700210','33846475, 0, 23700211',
                 'degree-table digest')


if __name__=='__main__':
    check()
