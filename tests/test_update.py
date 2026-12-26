import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import ValidationError
from scripts.update import ROOT, parse, update, validate

BASE = dict(id=1, tag_name="v1.0", published_at="2026-01-01T00:00:00Z",
            draft=False, prerelease=False)


class Catalogue(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "payloads.json"
        update([[BASE]], self.path)
        self.before = self.path.read_bytes()

    def test_committed(self):
        validate(parse((ROOT / "payloads.json").read_bytes()))

    def test_channels_and_pagination(self):
        preview = dict(BASE, id=3, tag_name="v2.0-rc.1", prerelease=True)
        newer = dict(BASE, id=2, tag_name="v1.1", published_at="2026-02-01T00:00:00Z")
        pages = [[preview, dict(BASE, draft=True)], [newer, BASE]]
        self.assertTrue(update(pages, self.path))
        rows = parse(self.path.read_bytes())["payloads"]
        self.assertEqual([r["version"] for r in rows], ["v1.1", "v2.0-rc.1"])
        self.assertEqual(rows[0]["firmware"]["developer_fpkg_profiles"], [])
        self.assertFalse(update(pages, self.path))

    def test_rejected(self):
        for page in ([], [BASE, dict(BASE, id=2)], [BASE, dict(BASE, tag_name="v2.0")],
                     [dict(BASE, draft=True)], [dict(BASE, prerelease="false")],
                     [dict(BASE, published_at="2025-01-01T00:00:00Z")],
                     [dict(BASE, published_at="invalid")], [dict(BASE, tag_name="../file")]):
            with self.subTest(page=page), self.assertRaises(ValueError):
                update([page], self.path)
            self.assertEqual(self.path.read_bytes(), self.before)

    def test_json(self):
        for data in ('{', '{"a":1,"a":2}'):
            with self.assertRaises(ValueError):
                parse(data)

    def test_schema(self):
        doc = parse(self.before)
        doc["payloads"][0]["filename"] = "unexpected"
        with self.assertRaises(ValidationError):
            validate(doc)

    def test_atomic_failure(self):
        with patch("scripts.update.os.replace", side_effect=OSError), self.assertRaises(OSError):
            update([[dict(BASE, id=2)]], self.path)
        self.assertEqual(self.path.read_bytes(), self.before)

    def test_failed_request(self):
        gh = self.path.parent / "gh"
        gh.write_text("#!/bin/sh\necho '[]'\nexit 1\n")
        gh.chmod(0o755)
        result = subprocess.run(["bash", ROOT / "scripts/check.sh"], cwd=gh.parent,
                                env={"PATH": f"{gh.parent}:/usr/bin:/bin"})
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.path.read_bytes(), self.before)

    def test_icon(self):
        import base64
        doc = parse((ROOT / "payloads.json").read_bytes())
        icons = parse((ROOT / doc["icons_url"]).read_bytes())["icons"]
        for row in doc["payloads"]:
            prefix, encoded = icons[row["icon_key"]].split(",")
            self.assertEqual(prefix, "data:image/png;base64")
            png = base64.b64decode(encoded, validate=True)
            self.assertEqual(png, (ROOT / "assets/elkerninostuff.png").read_bytes())
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
