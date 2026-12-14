"""Verify only known input files. Never unzip untrusted paths into a working tree."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MMLU = "screening/letters.csv"
DUPLICATE = "novelty/checks/data/letters.csv"


def manifest():
    result = {}
    for line in (ROOT / "docs/inputs.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        result[name] = digest
    return result


def destinations():
    files = manifest()
    return {**files, DUPLICATE: files[MMLU]}


def verify_inputs(prefixes=(), *, root=ROOT):
    """Verify installed files. Missing files are allowed only outside requested groups."""
    count = 0
    for name, expected in destinations().items():
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Unexpected link at {name}")
        if path.exists():
            if sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Unexpected bytes in {name}. Keep a copy and check docs/data.md.")
            count += 1
        elif name.startswith(prefixes):
            raise ValueError(f"Missing {name}. See docs/data.md or use python lab.py restore INPUTS.zip")
    return count


def restore(archive, *, root=ROOT):
    """Validate the entire archive and existing destinations before the first write."""
    verify_inputs(root=root)
    expected = manifest()
    payload = {}
    with ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(expected):
            raise ValueError("Unexpected, duplicate or missing files in archive")
        for name, digest in expected.items():
            if z.getinfo(name).file_size > 8 * 1024 * 1024:
                raise ValueError(f"Unexpected size for {name}")
            data = z.read(name)
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Checksum failed for {name}")
            payload[name] = data
    payload[DUPLICATE] = payload[MMLU]
    for name, data in payload.items():
        path = root / name
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
    print(f"Verified {verify_inputs(('',), root=root)} local paths from {len(expected)} input tables.")
