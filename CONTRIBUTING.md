# Contributing to modootoday/scoop-bucket

1. Place each Windows manifest at `bucket/<name>.json`.
2. Download archives exclusively from official `https://github.com/modootoday/<repo>/releases/download/...` URLs with verified 64-hex SHA-256 hashes.
3. Include `checkver` and `autoupdate` blocks and update `README.md`.
4. Validate locally before opening a PR:

```bash
python3 scripts/validate-manifests.py --check-urls
```
