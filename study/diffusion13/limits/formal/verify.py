"""Replay the SMT-LIB claims with Z3. No Python packages or network required."""
import argparse
from ctypes import CDLL, c_char_p, c_void_p
from ctypes.util import find_library
from pathlib import Path
import re
import shutil
from subprocess import PIPE, run
import sys

HERE = Path(__file__).resolve().parent
# Fixed manifest so an accidentally deleted file or claim cannot pass silently.
FILES = {
    "protocol": (2, 2),
    "association": (3, 2),
    "threshold": (5, 1),
    "density": (2, 1),
    "comb": (3, 1),
    "pulse": (7, 3),
    "tree": (3, 1),
    "reliability": (5, 1),
    "packing": (4, 0),
    "residue": (3, 1),
}


def library_backend(path):
    """Use the Z3 C API from a system shared library, with a fresh context per file."""
    lib = CDLL(path)

    def bind(name, result, *parameters):
        operation = getattr(lib, "Z3_" + name)
        operation.argtypes = parameters
        operation.restype = result
        return operation

    version = bind("get_full_version", c_char_p)().decode()
    config = bind("mk_config", c_void_p)
    context = bind("mk_context", c_void_p, c_void_p)
    evaluate = bind("eval_smtlib2_string", c_char_p, c_void_p, c_char_p)
    free_config = bind("del_config", None, c_void_p)
    free_context = bind("del_context", None, c_void_p)

    def solve(source):
        cfg = config()
        try:
            ctx = context(cfg)
            try:
                return evaluate(ctx, source.encode()).decode()
            finally:
                free_context(ctx)
        finally:
            free_config(cfg)

    return "libz3 " + version, solve


def executable_backend(path):
    def invoke(*args, source=""):
        proc = run([path, *args], input=source, text=True, stdout=PIPE, stderr=PIPE,
                   timeout=60)
        if proc.returncode or proc.stderr.strip():
            raise RuntimeError(proc.stdout + proc.stderr)
        return proc.stdout

    return invoke("-version").strip(), lambda source: invoke("-in", "-smt2", source=source)


def expected(source, totals):
    """Each check first asks for a model of the premises alone."""
    claims = re.findall(r'^\(echo "(prove|witness) ([a-z0-9-]+)"\)$', source, re.M)
    counts = tuple(sum(kind == label for kind, _ in claims) for label in ("prove", "witness"))
    if counts != totals or len(set(name for _, name in claims)) != len(claims):
        raise ValueError(f"Unexpected claims {claims}, expected counts {totals}")
    lines = []
    for kind, name in claims:
        lines.extend([kind + " " + name, "sat", "unsat" if kind == "prove" else "sat"])
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-missing", action="store_true",
                        help="Explicitly skip solver replay if no Z3 backend is installed.")
    parser.add_argument("--verbose", action="store_true", help="Print every solver reply.")
    args = parser.parse_args()
    jobs = []
    for stem, totals in FILES.items():
        source = (HERE / (stem + ".smt2")).read_text(encoding="utf-8")
        jobs.append((stem, source, expected(source, totals)))

    if executable := shutil.which("z3"):
        version, solve = executable_backend(executable)
    elif library := find_library("z3"):
        version, solve = library_backend(library)
    else:
        message = "No Z3 solver found. Install z3 on PATH or the system libz3 library."
        if args.allow_missing:
            print("SKIP:", message)
            return
        sys.exit(message)
    print(version)
    for stem, source, replies in jobs:
        received = solve(source).strip().splitlines()
        if args.verbose:
            print("\n".join(received))
        if received != replies:
            raise RuntimeError(f"{stem} expected {replies}, solver returned {received}")
        proved, witnessed = FILES[stem]
        print(f"{stem}: {proved} implications, {witnessed} countermodels")
    total = sum(sum(pair) for pair in FILES.values())
    print(f"{total} satisfiable premise sets, {2*total} solver replies checked.")


if __name__ == "__main__":
    main()
