#!/usr/bin/env python3
"""Pull-based Scoop manifest sync for official modootoday upstream releases (zero secrets)."""

from __future__ import annotations

import json
import os
import pathlib
import re
import urllib.request
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUCKET_DIR = ROOT / "bucket"
README = ROOT / "README.md"
STABLE_V1_TAG_RE = re.compile(r"^v(1)\.(\d+)\.(\d+)$")


def fetch_json(url: str) -> Any:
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


def find_asset_url(release: dict[str, Any], asset_name: str) -> str | None:
    for asset in release.get("assets", []):
        if asset.get("name") == asset_name:
            return asset.get("browser_download_url")
    return None


def update_readme_version(manifest_name: str, manifest_rel: str, version: str) -> None:
    if not README.exists():
        return
    rd = README.read_text(encoding="utf-8")
    pattern = (
        rf"(\|\s*\[`{re.escape(manifest_name)}`\]\({re.escape(manifest_rel)}\)"
        r"\s*\|\s*[^|]+\|\s*`)[^`]+(`)"
    )
    rd2 = re.sub(pattern, rf"\g<1>{version}\g<2>", rd)
    if rd2 != rd:
        README.write_text(rd2, encoding="utf-8", newline="\n")


def render_v1_manifest(base_manifest: dict[str, Any]) -> str:
    """Transform an upstream arks.json manifest into pinned 1.x GA LTS bucket/arks1.json."""
    out = json.loads(json.dumps(base_manifest))
    desc = str(out.get("description") or "").strip()
    if "1.x GA LTS" not in desc:
        out["description"] = f"{desc} (1.x GA LTS)" if desc else "arks 1.x GA LTS"
    # Export both `arks.exe` (for v1-only users) and `arks1` (for side-by-side v1+v2 coexistence).
    out["bin"] = ["arks.exe", ["arks.exe", "arks1"]]
    out["checkver"] = {
        "url": "https://api.github.com/repos/modootoday/arks/releases",
        "regex": '"tag_name":\\s*"v(1\\.\\d+\\.\\d+)"',
    }
    return json.dumps(out, indent=2) + "\n"


def sync_arks() -> bool:
    rel = fetch_json("https://api.github.com/repos/modootoday/arks/releases/latest")
    tag = rel["tag_name"]
    version = tag.lstrip("v")
    asset_url = find_asset_url(rel, "arks.json")
    if not asset_url:
        print(f"skip arks {tag}: no arks.json Scoop asset attached")
        return False

    new_text = fetch_text(asset_url)
    json.loads(new_text)
    target = BUCKET_DIR / "arks.json"
    old_text = target.read_text(encoding="utf-8") if target.exists() else ""
    changed = new_text != old_text
    if changed:
        target.write_text(new_text, encoding="utf-8", newline="\n")
        print(f"updated bucket/arks.json to {version}")
    else:
        print(f"arks Scoop manifest is up to date ({version})")

    update_readme_version("arks", "bucket/arks.json", version)
    return changed


def pick_latest_stable_v1_release(releases: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates: list[tuple[tuple[int, int, int], dict[str, Any]]] = []
    for rel in releases:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        tag = str(rel.get("tag_name") or "")
        match = STABLE_V1_TAG_RE.match(tag)
        if not match:
            continue
        if not find_asset_url(rel, "arks.json"):
            continue
        key = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
        candidates.append((key, rel))
    if not candidates:
        return None
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def sync_arks_v1() -> bool:
    releases = fetch_json("https://api.github.com/repos/modootoday/arks/releases?per_page=100")
    if not isinstance(releases, list):
        print("skip arks1: unexpected GitHub releases response")
        return False
    rel = pick_latest_stable_v1_release(releases)
    if rel is None:
        print("skip arks1: no stable v1.x release with arks.json asset found")
        return False

    tag = rel["tag_name"]
    version = tag.lstrip("v")
    asset_url = find_asset_url(rel, "arks.json")
    assert asset_url is not None
    base_data = json.loads(fetch_text(asset_url))
    new_text = render_v1_manifest(base_data)

    target = BUCKET_DIR / "arks1.json"
    old_text = target.read_text(encoding="utf-8") if target.exists() else ""
    changed = new_text != old_text
    if changed:
        target.write_text(new_text, encoding="utf-8", newline="\n")
        print(f"updated bucket/arks1.json to {version}")
    else:
        print(f"arks1 Scoop manifest is up to date ({version})")

    update_readme_version("arks1", "bucket/arks1.json", version)
    return changed


def main() -> int:
    changed_latest = sync_arks()
    changed_v1 = sync_arks_v1()
    changed = changed_latest or changed_v1
    print(f"SYNC_CHANGED={'true' if changed else 'false'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
