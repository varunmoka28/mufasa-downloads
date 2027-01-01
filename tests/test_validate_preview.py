import contextlib
import copy
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from scripts import validate_preview as gate

TAG = "preview-2027-01-02-candidate"
UUID = "83e84fec-5810-425e-abb5-cad3bb3e7c4c"
NOW = dt.datetime(2027, 1, 2, 12, 0, 0, tzinfo=dt.timezone.utc)
NAMES = [
    "3-Musketeers-1.6.3-build19-mac-preview.dmg",
    "3-Musketeers-1.8.4-Windows-preview-Setup.exe",
    "3-Musketeers-1.8.4-Windows-preview-portable.zip",
]
DATA = {name: ("synthetic " + name).encode() for name in NAMES}


def fixture(now=NOW):
    assets = [
        {"name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        for name, data in DATA.items()
    ]
    receipt = {
        "schema_version": 1, "review_id": UUID,
        "reviewed_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "approved", "release_tag": TAG, "assets": assets,
    }
    checksums = "".join(f"{a['sha256']}  {a['name']}\n" for a in assets)
    metadata = {
        "id": 19, "url": f"{gate.API}/releases/19", "tag_name": TAG, "draft": True,
        "assets": [
            {
                "id": i, "url": f"{gate.API}/releases/assets/{i}",
                "name": a["name"], "size": a["size"], "digest": "sha256:" + a["sha256"],
                "state": "uploaded",
            }
            for i, a in enumerate(assets, 20)
        ],
    }
    return receipt, checksums, metadata


class TestGate(unittest.TestCase):
    def setUp(self):
        self.receipt, self.sums, self.metadata = fixture()
        self.approved = gate.receipt_assets(self.receipt, TAG, NOW)

    def test_valid_fixture(self):
        gate.validate_checksums(self.sums, self.approved)
        self.assertEqual(gate.validate_metadata(self.metadata, TAG, self.approved), list(enumerate(NAMES, 20)))

    def test_bad_receipts(self):
        changes = [
            ("schema_version", True), ("schema_version", 2),
            ("review_id", "private-commit-hash"), ("review_id", "00000000-0000-0000-0000-000000000000"),
            ("status", "pending"), ("release_tag", "preview-other"),
            ("reviewed_at", "2026-12-25T11:59:59Z"), ("reviewed_at", "2027-01-02T12:00:01Z"),
            ("reviewed_at", "2027-01-02T12:00:00+00:00"), ("reviewed_at", "2027-02-31T12:00:00Z"),
            ("private_commit", "never-public"),
        ]
        for key, value in changes:
            with self.subTest(key=key, value=value):
                bad = {**self.receipt, key: value}
                with self.assertRaises(gate.GateError):
                    gate.receipt_assets(bad, TAG, NOW)

    def test_tag_paths_and_legacy(self):
        for tag in [gate.LEGACY, "preview-../escape", "-preview", "preview-..", "preview-x\nbad", "preview-x y"]:
            with self.subTest(tag=tag), self.assertRaises(gate.GateError):
                gate.validate_tag(tag)

    def test_bad_receipt_assets(self):
        variants = [self.receipt["assets"][:2], self.receipt["assets"] + [self.receipt["assets"][0]]]
        for field, value in [
            ("name", "../evil.dmg"), ("name", NAMES[1]),
            ("size", -1), ("size", True), ("size", gate.MAX_ASSET_SIZE + 1),
            ("sha256", "0" * 63), ("sha256", "A" * 64), ("private_url", "secret"),
        ]:
            item = copy.deepcopy(self.receipt["assets"])
            item[0][field] = value
            variants.append(item)
        windows = copy.deepcopy(self.receipt["assets"])
        windows[2]["name"] = NAMES[2].replace("1.8.4", "1.8.5")
        variants.append(windows)
        for i, assets in enumerate(variants):
            with self.subTest(i=i), self.assertRaises(gate.GateError):
                gate.receipt_assets({**self.receipt, "assets": assets}, TAG, NOW)

    def test_invalid_checksums(self):
        for bad in [self.sums + self.sums, self.sums.replace(NAMES[0], "../wrong.dmg"),
                    self.sums.replace("  ", " ", 1), self.sums[:-5], self.sums.replace(self.sums[:64], "0" * 64, 1)]:
            with self.subTest(bad=bad[:25]), self.assertRaises(gate.GateError):
                gate.validate_checksums(bad, self.approved)

    def test_draft_metadata_errors(self):
        cases = [
            {**self.metadata, "draft": False},
            {**self.metadata, "url": "https://api.github.com/repos/other/repo/releases/19"},
            {**self.metadata, "tag_name": "preview-not-approved"},
            {**self.metadata, "assets": self.metadata["assets"][:2]},
            {**self.metadata, "assets": self.metadata["assets"] + [self.metadata["assets"][0]]},
        ]
        for field, value in [
            ("name", NAMES[1]), ("id", 21), ("state", "new"), ("digest", None),
            ("digest", "sha256:" + "0" * 64), ("size", 3), ("url", "https://evil.invalid/download")
        ]:
            assets = copy.deepcopy(self.metadata["assets"])
            assets[0][field] = value
            cases.append({**self.metadata, "assets": assets})
        for i, bad in enumerate(cases):
            with self.subTest(i=i), self.assertRaises(gate.GateError):
                gate.validate_metadata(bad, TAG, self.approved)

    def test_actual_bytes_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for name, data in DATA.items():
                (directory / name).write_bytes(data)
            gate.validate_bytes(directory, self.approved)
            p = directory / NAMES[0]
            p.write_bytes(b"x" * len(DATA[NAMES[0]]))
            with self.assertRaises(gate.GateError):
                gate.validate_bytes(directory, self.approved)
            p.write_bytes(DATA[NAMES[0]])
            (directory / "extra").write_bytes(b"junk")
            with self.assertRaises(gate.GateError):
                gate.validate_bytes(directory, self.approved)
            (directory / "extra").unlink()
            p.unlink()
            with self.assertRaises(gate.GateError):
                gate.validate_bytes(directory, self.approved)

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "assets"
            directory.mkdir()
            for name, data in DATA.items():
                (directory / name).write_bytes(data)
            external = Path(tmp) / "external"
            external.write_bytes(DATA[NAMES[0]])
            p = directory / NAMES[0]
            p.unlink()
            p.symlink_to(external)
            with self.assertRaises(gate.GateError):
                gate.validate_bytes(directory, self.approved)
            dirlink = Path(tmp) / "alias"
            dirlink.symlink_to(directory, target_is_directory=True)
            with self.assertRaises(gate.GateError):
                gate.validate_bytes(dirlink, self.approved)

    def test_json_duplicate_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text('{"status":"pending","status":"approved"}')
            with self.assertRaises(gate.GateError):
                gate.read_json(p)

    def test_cli_plan_check_missing_and_tampered(self):
        receipt, checksums, metadata = fixture(dt.datetime.now(dt.timezone.utc))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "assets"
            directory.mkdir()
            for name, data in DATA.items():
                (directory / name).write_bytes(data)
            r, c, m = root / "receipt.json", root / "SHA256SUMS.txt", root / "draft.json"
            r.write_text(json.dumps(receipt))
            c.write_text(checksums)
            m.write_text(json.dumps(metadata))
            args = ["--tag", TAG, "--receipt", str(r), "--checksums", str(c), "--metadata", str(m)]
            with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(gate.main(["plan", *args]), 0)
                self.assertIn(f"20\t{NAMES[0]}", out.getvalue())
                self.assertEqual(gate.main(["check", *args, "--assets-dir", str(directory)]), 0)
                self.assertEqual(gate.main(["check", *args]), 1)
                (directory / NAMES[2]).write_bytes(b"fake")
                self.assertEqual(gate.main(["check", *args, "--assets-dir", str(directory)]), 1)
                r.unlink()
                self.assertEqual(gate.main(["plan", *args]), 1)


if __name__ == "__main__":
    unittest.main()
