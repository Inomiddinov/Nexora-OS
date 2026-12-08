import base64
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from offline import assemble, digest


class OfflineTests(unittest.TestCase):
    def fixture(self, base, signed=True):
        db, cache, media = base / "db", base / "cache", base / "media"
        (db / "sync").mkdir(parents=True)
        (base / "configs").mkdir()
        cache.mkdir()
        pkg = cache / "demo-1-1-any.pkg.tar.zst"
        pkg.write_bytes(b"simulated package archive")
        raw = f"%NAME%\ndemo\n\n%VERSION%\n1-1\n\n%FILENAME%\n{pkg.name}\n\n%SHA256SUM%\n{digest(pkg)}\n"
        if signed:
            raw += "\n%PGPSIG%\n" + base64.b64encode(b"fixture signature").decode() + "\n"
        raw = raw.encode()
        database = db / "sync/core.db"
        with tarfile.open(database, "w:gz") as archive:
            member = tarfile.TarInfo("demo/desc")
            member.size = len(raw)
            archive.addfile(member, io.BytesIO(raw))
        (base / "configs/snapshot.json").write_text(json.dumps({"databases": {"core": digest(database)}}))
        return db, cache, media, pkg

    def test_verified_content_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            db, cache, media, pkg = self.fixture(base)
            assemble(base, db, cache, media)
            self.assertEqual((media / "core" / pkg.name).read_bytes(), pkg.read_bytes())
            signature = media / "core" / (pkg.name + ".sig")
            self.assertEqual(signature.read_bytes(), b"fixture signature")
            self.assertIn(f"{digest(signature)}  core/{signature.name}\n", (media / "SHA256SUMS").read_text())
            self.assertEqual((media / "packages.txt").read_text(), "demo 1-1\n")

    def test_tampered_archive_and_missing_signature_rejected(self):
        for signed in (True, False):
            with tempfile.TemporaryDirectory() as temp:
                base = Path(temp)
                db, cache, media, pkg = self.fixture(base, signed)
                if signed:
                    pkg.write_bytes(b"unexpected content")
                with self.assertRaises(ValueError):
                    assemble(base, db, cache, media)

    def test_changed_database_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            db, cache, media, pkg = self.fixture(base)
            (db / "sync/core.db").write_bytes(b"bad")
            with self.assertRaises(ValueError):
                assemble(base, db, cache, media)
