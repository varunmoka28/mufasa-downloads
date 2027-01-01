#!/usr/bin/env python3
"""Read-only, fail-closed validator for a prospective Mufasa preview."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys
import uuid

REPO = "varunmoka28/mufasa-downloads"
API = f"https://api.github.com/repos/{REPO}"
LEGACY = "preview-2027-01-01"
MAX_AGE = dt.timedelta(days=7)
MAX_ASSET_SIZE = 2 * 1024**3
TAG = re.compile(r"preview-[A-Za-z0-9][A-Za-z0-9._-]{0,62}", re.ASCII)
HASH = re.compile(r"[a-f0-9]{64}", re.ASCII)
FORMATS = {
    "mac": re.compile(r"3-Musketeers-[0-9]+\.[0-9]+\.[0-9]+-build[0-9]+-mac-preview\.dmg", re.ASCII),
    "setup": re.compile(r"3-Musketeers-([0-9]+\.[0-9]+\.[0-9]+)-Windows-preview-Setup\.exe", re.ASCII),
    "portable": re.compile(r"3-Musketeers-([0-9]+\.[0-9]+\.[0-9]+)-Windows-preview-portable\.zip", re.ASCII),
}


class GateError(ValueError):
    """Release validation failed."""


def reject(reason):
    raise GateError(reason)


def json_unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            reject("duplicate JSON key")
        result[key] = value
    return result


def read_json(path):
    if path.stat().st_size > 1_000_000:
        reject("metadata or receipt exceeds maximum size")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=json_unique)


def exact_keys(obj, keys, label):
    if type(obj) is not dict or set(obj) != set(keys):
        reject(f"{label}: unexpected fields or missing fields")


def bounded_positive_int(value, max_value):
    return type(value) is int and 0 < value <= max_value


def digest_ok(value):
    return type(value) is str and HASH.fullmatch(value) is not None


def validate_tag(tag):
    if type(tag) is not str or TAG.fullmatch(tag) is None or tag == LEGACY or ".." in tag:
        reject("expected a safe, new prospective preview tag")


def validate_assets(assets):
    if type(assets) is not list or len(assets) != 3:
        reject("expected exactly three receipt assets")
    result, platforms, windows_versions = {}, set(), set()
    for asset in assets:
        exact_keys(asset, {"name", "size", "sha256"}, "receipt asset")
        name, size, digest = asset["name"], asset["size"], asset["sha256"]
        if type(name) is not str or len(name) > 160 or name in result:
            reject("invalid or duplicate asset name")
        matches = [(kind, p.fullmatch(name)) for kind, p in FORMATS.items() if p.fullmatch(name)]
        if len(matches) != 1:
            reject("unexpected asset filename")
        kind, match = matches[0]
        if kind in platforms:
            reject("duplicate asset platform")
        platforms.add(kind)
        if kind in ("setup", "portable"):
            windows_versions.add(match.group(1))
        if not bounded_positive_int(size, MAX_ASSET_SIZE) or not digest_ok(digest):
            reject("invalid asset size or SHA-256")
        result[name] = (size, digest)
    if platforms != set(FORMATS) or len(windows_versions) != 1:
        reject("missing platform or inconsistent Windows versions")
    return result


def receipt_assets(receipt, tag, now):
    validate_tag(tag)
    exact_keys(receipt, {"schema_version", "review_id", "reviewed_at", "status", "release_tag", "assets"}, "receipt")
    if type(receipt["schema_version"]) is not int or receipt["schema_version"] != 1:
        reject("unsupported receipt schema")
    if receipt["status"] != "approved" or receipt["release_tag"] != tag:
        reject("receipt is not approved for this tag")
    review_id = receipt["review_id"]
    try:
        if type(review_id) is not str or str(uuid.UUID(review_id)) != review_id or uuid.UUID(review_id).int == 0:
            reject("invalid opaque review ID")
    except (ValueError, AttributeError, TypeError):
        reject("invalid opaque review ID")
    reviewed_at = receipt["reviewed_at"]
    if type(reviewed_at) is not str or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", reviewed_at, re.ASCII):
        reject("invalid review timestamp")
    try:
        reviewed = dt.datetime.strptime(reviewed_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        reject("invalid review timestamp")
    age = now - reviewed
    if age < dt.timedelta(0) or age > MAX_AGE:
        reject("receipt is future-dated or older than 7 days")
    return validate_assets(receipt["assets"])


def validate_checksums(text, assets):
    observed = {}
    for line in text.splitlines():
        # Exact GNU SHA-256 manifest format; no paths or escaped names.
        match = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9._-]+)", line, re.ASCII)
        if match is None:
            reject("malformed checksum line")
        digest, name = match.groups()
        if name in observed:
            reject("duplicate checksum filename")
        observed[name] = digest
    if observed != {name: digest for name, (_, digest) in assets.items()}:
        reject("checksums do not exactly match approved receipt")


def validate_metadata(metadata, tag, approved):
    if type(metadata) is not dict or metadata.get("tag_name") != tag or metadata.get("draft") is not True:
        reject("expected GitHub draft release with approved tag")
    release_id = metadata.get("id")
    if not bounded_positive_int(release_id, 2**63 - 1) or metadata.get("url") != f"{API}/releases/{release_id}":
        reject("invalid draft release ID or repository URL")
    items = metadata.get("assets")
    if type(items) is not list or len(items) != len(approved):
        reject("draft asset count differs from receipt")
    plan, seen_names, seen_ids = [], set(), set()
    for asset in items:
        if type(asset) is not dict:
            reject("invalid draft asset metadata")
        name, asset_id = asset.get("name"), asset.get("id")
        if type(name) is not str or name not in approved or name in seen_names:
            reject("unexpected or duplicate draft asset name")
        if not bounded_positive_int(asset_id, 2**63 - 1) or asset_id in seen_ids:
            reject("invalid or duplicate draft asset ID")
        size, digest = approved[name]
        if (type(asset.get("size")) is not int or asset["size"] != size
                or asset.get("digest") != f"sha256:{digest}" or asset.get("state") != "uploaded"
                or asset.get("url") != f"{API}/releases/assets/{asset_id}"):
            reject("draft asset metadata, state, size or digest differs from approved receipt")
        seen_names.add(name)
        seen_ids.add(asset_id)
        plan.append((asset_id, name))
    if seen_names != set(approved):
        reject("missing draft assets")
    return sorted(plan)


def validate_bytes(directory, approved):
    if not directory.is_dir() or directory.is_symlink():
        reject("asset directory missing or symlink")
    actual = {p.name: p for p in directory.iterdir()}
    if set(actual) != set(approved):
        reject("staged artifact directory must contain exactly the approved assets")
    for name, (size, expected) in approved.items():
        path = actual[name]
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            reject("staged artifact is missing, not a regular file, or size mismatched")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            reject("staged artifact SHA-256 differs from approved receipt")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "check"))
    parser.add_argument("--tag", required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--checksums", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--assets-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        approved = receipt_assets(read_json(args.receipt), args.tag, dt.datetime.now(dt.timezone.utc))
        if args.checksums.stat().st_size > 4096:
            reject("checksums manifest too large")
        validate_checksums(args.checksums.read_text(encoding="utf-8"), approved)
        plan = validate_metadata(read_json(args.metadata), args.tag, approved)
        if args.mode == "plan":
            for asset_id, name in plan:
                print(f"{asset_id}\t{name}")
        else:
            if args.assets_dir is None:
                reject("full check requires --assets-dir")
            validate_bytes(args.assets_dir, approved)
            print("PASS: approved, fresh parity receipt, draft metadata and all three staged SHA-256 digests agree.")
        return 0
    except (GateError, OSError, UnicodeError, json.JSONDecodeError):
        # Do not echo paths or arbitrary invalid receipt fields into public CI logs.
        print("FAIL: invalid, missing, stale or mismatched release evidence. Hold publication.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
