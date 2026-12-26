"""Replay the fixed numerical checks and compare the article's tables and plot."""
from decimal import Decimal as D
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def run(name, *args):
    command = [sys.executable, "-I", "-B", name, *args]
    result = subprocess.run(command, cwd=HERE, stdout=subprocess.PIPE,
                            encoding="ascii", check=True)
    print(result.stdout, end="")
    return result.stdout.splitlines()


def table(source, label):
    text = source.split(r"\label{tab:" + label + "}", 1)[1]
    body = text.split(r"\midrule", 1)[1].split(r"\bottomrule", 1)[0]
    return [[cell.strip().strip("$") for cell in row.split("&")]
            for row in body.split(r"\\") if row.strip()]


def check_finite(source, lines):
    rows = [line.split() for line in lines[1:]]
    assert len(rows) == 5
    expected = [[f"{int(m):,}", f"{int(n):,}", lo, hi, public]
                for m, n, lo, hi, public, gain in rows]
    assert table(source, "finite") == expected, "Table 1"
    assert D(rows[2][3]) - D(rows[2][2]) < D("0.000002")
    assert D(rows[-1][2]) - D(rows[-1][4]) >= D("0.01283114")


def check_small(source, lines):
    expected = []
    pattern = (r"m=(\d+), flips=([^,]+), \d+ partitions, sizes=([\d.]+), "
               r"hidden=([\d.]+), triple prior=[\d.]+, center step=([-.\d]+)")
    for line in lines:
        record = re.fullmatch(pattern, line)
        if record:
            m, rate, public, hidden, step = record.groups()
            expected.append([f"({m},{int(m)+2})", rate, f"{D(public):.8f}",
                             f"{D(hidden):.8f}", f"{D(step):+.8f}"])
    assert len(expected) == 4 and table(source, "small") == expected, "Table 2"


def check_window(source, lines):
    rows = [line.split() for line in lines[1:]]
    assert len(rows) == 16 and table(source, "window") == rows, "Table 3"
    data = [(D(0), D("0.3") * (6 - 4 * D(2).sqrt()))]
    for h, _, _, lo, hi in rows:
        assert D(hi) - D(lo) <= D("0.0000043")
        data.append((D(h), (D(lo) + D(hi)) / 2))
    points = re.findall(r"\\put\(([\d.]+),([\d.]+)\)\{\\circle\*\{3\.5\}\}", source)
    assert len(points) == len(data)
    for (x, y), (h, value) in zip(points, data):
        assert D(x) == 40 + 112*h
        # The y coordinates are printed in hundredths of a TeX point.
        assert abs(D(y) - (15 + 3650 * (value - D("0.075")))) <= D("0.0051"), h


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    source = (HERE / "AnonymousPrediction.tex").read_text(encoding="utf-8")
    args = ("--baseline", "08.csv") if (HERE / "08.csv").is_file() else ()
    small = run("check.py", *args)
    run("finite.py")
    finite = run("bounds.py")
    window = run("window.py")
    run("audit_window.py")
    check_finite(source, finite)
    check_small(source, small)
    check_window(source, window)
    print("Verified 25 rows across Tables 1-3 and 17 plotted points in Figure 1.")


if __name__ == "__main__":
    main()
