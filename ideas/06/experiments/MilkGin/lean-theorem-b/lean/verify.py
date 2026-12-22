"""Rebuild the Theorem B modules with Lean, then inspect transitive axioms."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
FILES = ("Core", "Upper", "Lower", "Main")
THEOREMS = ["JudgeMinimax." + name for name in
            ("theoremB", "theoremB_value", "theoremB_prior", "ytie_regret_le",
             "lower_bound", "lower_bound_prior", "lower_bound_attained",
             "P1_isWorld", "P2_isWorld", "P1_P2_same_prior", "P1_prior", "P2_prior")]
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def main():
    with tempfile.TemporaryDirectory() as work:
        env = os.environ.copy()
        env["LEAN_PATH"] = work + os.pathsep + env.get("LEAN_PATH", "")

        def run(*args, source=None):
            p = subprocess.run(["lean", *args], cwd=HERE, env=env, input=source,
                               capture_output=True, text=True, encoding="utf-8")
            out = p.stdout + p.stderr
            if p.returncode or "sorry" in out or "error:" in out or "warning:" in out:
                raise SystemExit(out or f"Lean failed with status {p.returncode}")
            return out

        version = run("--version")
        if "version 4.8.0," not in version:
            raise SystemExit("Use Lean 4.8.0 and mathlib v4.8.0")
        print(version.strip())
        for name in FILES:
            run("-o", str(Path(work) / (name + ".olean")), name + ".lean")
            print("Checked", name, flush=True)
        audit = "".join(f"import {name}\n" for name in FILES)
        audit += "".join(f"#print axioms {name}\n" for name in THEOREMS)
        output = run("--stdin", source=audit)
        for name in THEOREMS:
            match = re.search(r"'" + re.escape(name) +
                              r"' depends on axioms:\s*\[([^\]]*)\]", output)
            if not match or set(re.split(r",\s*", match[1].strip())) - ALLOWED:
                raise SystemExit(f"Axiom check failed for {name}\n{output}")
        print(output.strip())


if __name__ == "__main__":
    main()