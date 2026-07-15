# Vendored upstream sources

| Directory | Source | Role |
|-----------|--------|------|
| `asn1Play/` | https://github.com/impratikjaiswal/asn1Play | ASN.1 engine + schemas + samples (GPL-3.0) |
| `playHelpers/` | https://github.com/AmenityPj/playHelpers | Shared utilities |
| `tlvPlay/` | https://github.com/impratikjaiswal/tlvPlay | TLV parsing helper |

These are cloned/extracted snapshots so the offline app and tests work without network after setup.

**Local patch:** `asn1Play/asn1_play/__init__.py` exports `PACKAGE_NAME` (empty in upstream), required for `Folders` imports.
