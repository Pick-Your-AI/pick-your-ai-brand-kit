"""Verify the GitHub team avatars archive manifest, hierarchy paths, formats, and SHA-256 checksums."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT / "graphics" / "team-avatars"
MANIFEST_PATH = ARCHIVE_DIR / "manifest.json"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FORBIDDEN_URL_TOKENS = ("token=", "sig=", "signature=", "x-amz-", "gho_", "ghp_", "github_pat_")


def detect_format_and_dims(data: bytes) -> tuple[str, tuple[int, int] | None]:
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return "png", (w, h)
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg", None
    if data.startswith((b"GIF87a", b"GIF89a")) and len(data) >= 10:
        w, h = struct.unpack("<HH", data[6:10])
        return "gif", (w, h)
    if data.startswith(b"RIFF") and len(data) >= 12 and data[8:12] == b"WEBP":
        return "webp", None
    stripped = data.lstrip()
    if stripped.startswith((b"<svg", b"<?xml")) and b"<svg" in stripped[:1024]:
        return "svg", None
    return "unknown", None


class TeamAvatarsArchiveTest(unittest.TestCase):
    def test_manifest_and_files_match_one_to_one(self) -> None:
        raw_manifest = MANIFEST_PATH.read_text(encoding="utf-8")
        low_manifest = raw_manifest.lower()
        for token in FORBIDDEN_URL_TOKENS:
            self.assertNotIn(token, low_manifest, f"Forbidden token {token!r} found in manifest")

        manifest = json.loads(raw_manifest)
        teams = manifest["teams"]
        coverage = manifest["coverage"]

        self.assertEqual(manifest["organization"], "Pick-Your-AI")
        self.assertEqual(coverage["teams_archived"], len(teams))
        self.assertGreater(len(teams), 0)
        if coverage["teams_withheld"] > 0 or coverage["teams_inaccessible"] > 0:
            self.assertNotEqual(coverage["status"], "complete")

        disk_files = sorted(
            p.relative_to(ROOT).as_posix()
            for p in ARCHIVE_DIR.rglob("*")
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )
        manifest_paths = sorted(entry["path"] for entry in teams)
        self.assertEqual(manifest_paths, disk_files)

        slugs_seen: set[str] = set()
        for entry in teams:
            slug = entry["slug"]
            self.assertNotIn(slug, slugs_seen, f"Duplicate slug {slug}")
            slugs_seen.add(slug)
            self.assertRegex(slug, SLUG_RE)

            ancestors = entry["ancestors"]
            parent_slug = entry["parent_slug"]
            if ancestors:
                self.assertEqual(parent_slug, ancestors[-1])
            else:
                self.assertIsNone(parent_slug)

            expected_rel_inside = "/".join([*ancestors, slug, f"avatar.{entry['format']}"])
            self.assertEqual(entry["relative_path"], expected_rel_inside)
            self.assertEqual(entry["path"], f"graphics/team-avatars/{expected_rel_inside}")

            file_path = ROOT / entry["path"]
            data = file_path.read_bytes()
            detected_fmt, dims = detect_format_and_dims(data)
            self.assertEqual(detected_fmt, entry["format"], f"Format mismatch for {slug}")
            if dims is not None:
                self.assertEqual(dims, (entry["width"], entry["height"]), f"Dimensions mismatch for {slug}")
            self.assertEqual(len(data), entry["bytes"], f"Byte size mismatch for {slug}")
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"], f"SHA-256 mismatch for {slug}")

            prov = entry["provenance"]
            self.assertIn("upload_date", prov)
            self.assertIn("author", prov)

        # Every parent referenced by an archived entry must also exist in the manifest
        for entry in teams:
            if entry["parent_slug"] is not None:
                self.assertIn(entry["parent_slug"], slugs_seen)


if __name__ == "__main__":
    unittest.main()
