#!/usr/bin/env python3
"""Pull-based Scoop manifest sync for official modootoday upstream releases (zero secrets)."""

from __future__ import annotations

import json
import os
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUCKET_DIR = ROOT / "bucket"
README = ROOT / "README.md"


def fetch_json(url: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "modootoday-scoop-sync/1.0",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "modootoday-scoop-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def sync_arks() -> bool:
    rel = fetch_json("https://api.github.com/repos/modootoday/arks/releases/latest")
    tag = rel["tag_name"]
    version = tag.lstrip("v")
    asset_url = None
    for asset in rel.get("assets", []):
        if asset["name"] == "arks.json":
            asset_url = asset["browser_download_url"]
            break
    if not asset_url:
        print(f"skip arks {tag}: no arks.json Scoop asset attached")
        return False

    new_text = fetch_text(asset_url)
    json.loads(new_text)
    target = BUCKET_DIR / "arks.json"
    old_text = target.read_text(encoding="utf-8") if target.exists() else ""
    if new_text == old_text:
        print(f"arks Scoop manifest is up to date ({version})")
        return False

    target.write_text(new_text, encoding="utf-8")
    if README.exists():
        rd = README.read_text(encoding="utf-8")
        rd2 = re.sub(
            r"(\|\s*\[`arks`\]\(bucket/arks\.json\)\s*\|\s*`arks\.exe`\s*\|\s*`)[^`]+(`)",
            rf"\g<1>{version}\g<2>",
            rd,
        )
        README.write_text(rd2, encoding="utf-8")
    print(f"updated bucket/arks.json to {version}")
    return True


def main() -> int:
    changed = sync_arks()
    print(f"SYNC_CHANGED={'true' if changed else 'false'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
