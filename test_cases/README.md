# Test cases (DER / ASN.1 corpus)

Canonical fixture folder for **RSP (GSMA SGP.22)** and **Profile (TCA SAIP)** parse tests.

## Layout

| Path | Content |
|------|---------|
| `manifest.yaml` | Machine-readable index of golden + synthetic cases |
| `AuthenticateServer*_*.txt` | Website-matched AuthenticateServer Request/Response |
| `rsp/` | SGP.22 DER hex samples |
| `profile/` | TCA ProfileElement / PE_End samples |
| `templates/` | Minimal ASN.1 for encode→decode round-trips |
| `_source/` | Raw LPAC logs (**not** for public git; gitignored) |

## Adding a case

1. Put `input` hex (or ASN.1) under `test_cases/` (or `rsp/` / `profile/`).
2. Optionally add `expected` ASN.1 golden (website-style).
3. Register in `manifest.yaml`:

```yaml
  - id: my_case_001
    family: rsp          # or profile
    schema: GSMA_SGP_22_v3_1
    object: StoreMetadataRequest
    input: rsp/my.hex
    expected: null       # or path to expected.asn1
    format: der
```

4. Run: `pytest tests -v`

## Schemas

Use names from `--list-schemas`, e.g. `GSMA_SGP_22_v3_1`, `TCA_EPP_v3_3_1`.
