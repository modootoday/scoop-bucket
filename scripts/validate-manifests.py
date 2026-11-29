#!/usr/bin/env python3
"""Validate all Scoop manifests in bucket/*.json for schema, policy, and URL health."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUCKET_DIR = ROOT / "bucket"
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
ALLOWED_PREFIX = "https://github.com/modootoday/"


def check_url(url: str) -> None:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "modootoday-scoop-ci/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        if resp.status >= 400:
            raise RuntimeError(f"HTTP {resp.status} for {url}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate modootoday/scoop-bucket manifests")
    parser.add_argument("--check-urls", action="store_true", help="Verify archive URLs return HTTP 2xx/3xx")
    args = parser.parse_args()

    manifests = sorted(BUCKET_DIR.glob("*.json"))
    if not manifests:
        print("FAIL: no bucket/*.json manifests found", file=sys.stderr)
        return 1

    errors: list[str] = []
    for path in manifests:
        rel = path.relative_to(ROOT).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON: {exc}")
            continue

        for req_key in ("version", "description", "homepage", "license", "architecture", "bin"):
            if req_key not in data:
                errors.append(f"{rel}: missing required key '{req_key}'")

        arch_map = data.get("architecture", {})
        if not isinstance(arch_map, dict) or not arch_map:
            errors.append(f"{rel}: architecture must be a non-empty object")
            continue

        for arch_name, entry in arch_map.items():
            url = entry.get("url", "")
            sha = entry.get("hash", "")
            if not url.startswith(ALLOWED_PREFIX):
                errors.append(f"{rel} ({arch_name}): disallowed URL {url}")
            elif args.check_urls:
                try:
                    check_url(url)
                except Exception as exc:
                    errors.append(f"{rel} ({arch_name}): unreachable URL {url}: {exc}")
            if not SHA_RE.match(str(sha)):
                errors.append(f"{rel} ({arch_name}): invalid sha256 hash '{sha}'")

        print(f"OK: {rel} (version={data.get('version')}, arches={sorted(arch_map.keys())})")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(f"PASS: validated {len(manifests)} manifests cleanly")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
