"""Build an offline mirror from exactly the archives that pacman verified."""

import base64
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tarfile


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def entries(database):
    with tarfile.open(database, "r:*") as archive:
        for member in archive:
            if member.name.endswith("/desc"):
                raw = archive.extractfile(member).read().decode()
                yield dict(section.split("\n", 1) for section in raw.strip().split("\n\n"))


def assemble(root, db, cache, media):
    snapshot = json.loads((root / "configs/snapshot.json").read_text())
    available = {}
    sums = []
    for repo, expected in snapshot["databases"].items():
        source = db / "sync" / (repo + ".db")
        if digest(source) != expected:
            raise ValueError(f"Unexpected {repo} database for the selected date")
        dest = media / repo
        dest.mkdir(parents=True)
        shutil.copyfile(source, dest / source.name)
        sums.append(f"{expected}  {repo}/{source.name}")
        for entry in entries(source):
            available[entry["%FILENAME%"]] = (dest, entry)
    manifest = []
    for path in sorted(cache.glob("*.pkg.tar.*")):
        if path.name.endswith(".sig"):
            continue
        dest, entry = available[path.name]
        if not entry.get("%PGPSIG%") or digest(path) != entry["%SHA256SUM%"]:
            raise ValueError(f"Signature metadata or checksum missing for {path.name}")
        shutil.copyfile(path, dest / path.name)
        sums.append(f"{entry['%SHA256SUM%']}  {dest.name}/{path.name}")
        signature = dest / (path.name + ".sig")
        signature.write_bytes(base64.b64decode(entry["%PGPSIG%"], validate=True))
        sums.append(f"{digest(signature)}  {dest.name}/{signature.name}")
        manifest.append(f"{entry['%NAME%']} {entry['%VERSION%']}")
    if not manifest:
        raise ValueError("Empty offline package set")
    (media / "packages.txt").write_text("\n".join(sorted(manifest)) + "\n")
    (media / "SHA256SUMS").write_text("\n".join(sums) + "\n")


if __name__ == "__main__":
    assemble(*(Path(item).resolve() for item in sys.argv[1:]))
