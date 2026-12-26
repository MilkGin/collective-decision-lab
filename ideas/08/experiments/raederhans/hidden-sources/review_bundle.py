"""Collect only the current paper and its deterministic numerical supplement."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
FILES = (
    "AnonymousPrediction.tex", "AnonymousPrediction.pdf",
    "AnonymousPrediction-TwoColumn.pdf", "REPRODUCE.md",
    "reproduce.py", "check.py", "finite.py", "bounds.py",
    "window.py", "window.csv", "audit_window.py",
)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="A new .zip file outside this directory")
    output = parser.parse_args().destination.resolve()
    if output.suffix.lower() != ".zip" or output.is_relative_to(HERE):
        parser.error("Choose a .zip filename outside the experiment directory.")
    payload = {name: (HERE / name).read_bytes() for name in FILES}
    payload["08.csv"] = (HERE.parents[4] / "screening" / "08.csv").read_bytes()
    manifest = "".join(f"{sha256(data).hexdigest()}  {name}\n"
                       for name, data in sorted(payload.items()))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in payload.items():
            archive.writestr(name, data)
        archive.writestr("SHA256SUMS", manifest)
    print(f"Packed {len(payload)} files and SHA256SUMS in {output.name}.")


if __name__ == "__main__":
    main()
