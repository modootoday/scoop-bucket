<h1 align="center">modootoday/scoop-bucket</h1>

<p align="center">
  Official <a href="https://scoop.sh/">Scoop</a> bucket for <a href="https://github.com/modootoday"><strong>modootoday</strong></a> open-source developer tools on Windows.
</p>

<p align="center">
  <a href="https://github.com/modootoday/scoop-bucket/actions/workflows/ci.yml"><img src="https://github.com/modootoday/scoop-bucket/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue" alt="License" /></a>
  <a href="https://modoo.today"><img src="https://img.shields.io/badge/org-modootoday-0a66c2" alt="modootoday" /></a>
  <a href="https://github.com/modootoday/homebrew-tap"><img src="https://img.shields.io/badge/macOS%20%2F%20Linux-Homebrew%20Tap-fbb040" alt="Homebrew Tap" /></a>
</p>

---

## Quick Start

Add the official **modootoday** bucket once, then install any tool in PowerShell:

```powershell
scoop bucket add modootoday https://github.com/modootoday/scoop-bucket
scoop install modootoday/arks
scoop install modootoday/arks1   # 1.x GA LTS line (coexists via `arks1` shim)
scoop install modootoday/specfold
```

Update installed tools anytime:

```powershell
scoop update
scoop update arks specfold
```

## Available Manifests

| Manifest | Binaries | Version | Architectures | Description | Docs |
|----------|----------|---------|---------------|-------------|------|
| [`arks`](bucket/arks.json) | `arks.exe` | `1.3.12` | `64bit`, `arm64` | Native Rust Git-compatible revision CLI, daemon, forge client, and self-hosted server (latest GA line) | [arks.build](https://arks.build/) |
| [`arks1`](bucket/arks1.json) | `arks.exe`, `arks1` | `1.3.12` | `64bit`, `arm64` | Pinned `1.x` GA LTS maintenance line of `arks` (coexists side-by-side with `arks`) | [arks.build](https://arks.build/) |
| [`specfold`](bucket/specfold.json) | `spec.exe`, `specfold.exe` | `0.11.0` | `64bit` | Repository design, planning, and maintenance CLI for humans and AI agents | [specfold.build](https://specfold.build) |

> **Using macOS or Linux?** Install modootoday CLI tools via our official Homebrew tap: [`modootoday/homebrew-tap`](https://github.com/modootoday/homebrew-tap).

## Verification & Security Honesty

- Every manifest in `bucket/*.json` downloads prebuilt release archives exclusively from `https://github.com/modootoday/...` and verifies 64-hex SHA-256 checksums.
- CI validates JSON structure, manifest policy, URL reachability, and live Scoop installation on `windows-2025` on every pull request.
- A daily zero-secret pull-based sync workflow (`sync-manifests.yml`) checks upstream `modootoday/*` releases and opens pull requests automatically.
- **Unsigned binaries notice:** Windows archives distributed through this bucket are checksum-verified (`SHA256SUMS`) and unsigned; no Authenticode code signing is claimed.

## Uninstall

```powershell
scoop uninstall arks specfold
scoop bucket rm modootoday
```

## Contributing, Security & License

- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md).
- **Security:** Report security issues privately via [GitHub Security Advisories](https://github.com/modootoday/scoop-bucket/security/advisories/new). See [SECURITY.md](SECURITY.md).
- **License:** Dual-licensed under **Apache-2.0 OR MIT** ([`LICENSE`](LICENSE), [`LICENSE-APACHE`](LICENSE-APACHE), [`LICENSE-MIT`](LICENSE-MIT)).
