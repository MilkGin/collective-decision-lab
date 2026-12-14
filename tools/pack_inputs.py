"""Package only the expected, hash-matched derived tables after an upstream rebuild."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from tools.inputs import manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    root = parser.parse_args().source
    data = {}
    for filename, digest in manifest().items():
        payload = (root / filename).read_bytes()
        if sha256(payload).hexdigest() != digest:
            parser.error(f"Unexpected bytes for {filename}")
        data[filename] = payload
    with ZipFile(root / "inputs.zip", "x", compression=ZIP_DEFLATED) as archive:
        for filename, payload in data.items():
            archive.writestr(filename, payload)


if __name__ == "__main__":
    main()
