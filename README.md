# ASN1 Play — Offline Standalone

Local, offline ASN.1 **encoder / decoder / validator** for:

- **GSMA SGP.22** (RSP — Remote SIM Provisioning)
- **GSMA SGP.32**
- **TCA eUICC Profile Package (SAIP)** and inherited types

Based on the open-source [asn1Play](https://github.com/impratikjaiswal/asn1Play) engine used by [amenitypj.in/asn1Play](https://amenitypj.in/asn1Play).  
**No internet** is required after setup. The portable Windows build needs **no Python install**.

## Quick start (developers)

### Linux / macOS

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
.venv/bin/python -m offline_app.cli_entry --web
.venv/bin/python -m pytest tests -v
```

### Windows

```powershell
.\scripts\setup.ps1
.\.venv\Scripts\python.exe -m offline_app.cli_entry --web
.\.venv\Scripts\python.exe -m pytest tests -v
```

### Decode AuthenticateServerResponse (website-clean output)

```bash
.venv/bin/python -m offline_app.cli_entry --cli \
  -i @test_cases/AuthenticateServerResponse_input.txt \
  --input-format der --output-format asn1 \
  --schema GSMA_SGP_22_v3_1 --object AuthenticateServerResponse
```

Output starts with `authenticateResponseOk : {` (no error banners).

Useful flags: `--list-schemas`, `--list-objects SCHEMA`, `--version`, `--json`.

## Portable EXE (Windows)

```powershell
.\packaging\build.ps1
# then run:
.\dist\Asn1PlayStandalone\Asn1Play.exe
```

## Offline UI

The local web UI defaults to **GSMA_SGP_22_v3_1**, filters long object lists, and supports:

- **Ctrl/⌘+Enter** to submit
- **Copy** / **Download** for output
- Sample load from the curated `test_cases/` corpus

## Repository layout

| Path | Purpose |
|------|---------|
| `vendor/asn1Play` | Upstream engine + schemas + samples (GPL-3.0) |
| `vendor/playHelpers`, `vendor/tlvPlay` | Dependencies |
| `offline_app/` | Offline web UI + CLI shell |
| `test_cases/` | **Canonical DER/ASN.1 corpus** (RSP + Profile) |
| `tests/` | Pytest suite (goldens, matrix, inventory, API) |
| `packaging/` | PyInstaller build |
| `dist/` | Build output (not committed) |

## Test cases (`test_cases/`)

All golden DER vectors live under `test_cases/` and are indexed by `test_cases/manifest.yaml`.

| Family | Examples |
|--------|----------|
| **RSP** | AuthenticateServerRequest/Response, StoreMetadataRequest, UpdateMetadataRequest, Certificate |
| **Profile** | ProfileElement, PE_End, ProfileHeader (synthetic) |

Add new vectors: see [test_cases/README.md](test_cases/README.md).

```bash
.venv/bin/python -m pytest tests -v
# Profile-only (legacy path still works):
.venv/bin/python -m pytest tests/profile -v
```

Coverage tiers:

- **A** Real goldens (including website-matched AuthenticateServer*)
- **B** Synthetic ASN.1 encode→decode for critical PDUs without external hex
- **C** Schema inventory: all critical RSP/Profile object names present
- **D** Offline Flask API / CLI smoke tests

## License & attribution

- This packaging and tests: see [LICENSE](LICENSE) (GPL-3.0, same family as upstream).
- Core engine: **asn1Play** by Pratik Jaiswal — https://github.com/impratikjaiswal/asn1Play  
- Helpers: [AmenityPj/playHelpers](https://github.com/AmenityPj/playHelpers), [tlvPlay](https://github.com/impratikjaiswal/tlvPlay)

Do **not** commit production LPAC logs with live credentials; put captures under `test_cases/_source/` (gitignored).
