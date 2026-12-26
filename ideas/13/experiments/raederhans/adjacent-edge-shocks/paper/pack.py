"""Recreate the classification review bundle without modifying the checkout."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def pack(destination):
    paper = Path(__file__).resolve().parent
    sources = {"manuscript/" + name: paper / name
               for name in ("Classification.pdf", "Classification.tex")}
    sources["supplement/README.md"] = paper / "REPRODUCE.md"
    for name in ("small.py", "tree_bounds.py", "witnesses.py"):
        sources["supplement/" + name] = paper.parent / name
    for name in ("atlas.py", "audit.py", "certificate.py", "nine.cpp", "subsets.cpp"):
        sources["supplement/paper/" + name] = paper / name

    files = {key: sources[key].read_bytes() for key in sorted(sources)}
    checksums = "".join(f"{hashlib.sha256(data).hexdigest()}  {key}\n"
                        for key, data in files.items())
    if checksums != (paper / "Classification.sha256").read_text(encoding="ascii"):
        raise SystemExit("Files differ from the reviewed version. Check Classification.sha256.")
    files["SHA256SUMS"] = checksums.encode("ascii")
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        for key, data in files.items():
            archive.writestr(key, data)
    print(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="a new zip file outside the checkout")
    pack(parser.parse_args().destination)
