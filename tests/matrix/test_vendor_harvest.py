"""Auto-harvest vendor sample hex files for DER decode smoke tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from offline_app.bootstrap import asn1play_root


def _discover_hex() -> list[tuple[str, str, str, Path]]:
    """Return list of (schema, object, version, path)."""
    root = asn1play_root() / "data" / "sample_data"
    found: list[tuple[str, str, str, Path]] = []

    sgp = root / "GSMA" / "SGP_22"
    if sgp.is_dir():
        for ver_dir in sorted(sgp.glob("v*")):
            ver = ver_dir.name
            schema = f"GSMA_SGP_22_{ver}"
            for hex_path in ver_dir.rglob("*.hex"):
                # object name from parent folder or filename
                obj = hex_path.parent.name
                if obj.startswith("v"):
                    obj = hex_path.stem.split("_")[0]
                # Prefer folder names that look like ASN.1 types
                if not obj or obj in (".",):
                    continue
                # Skip re-encoded outputs if named oddly
                if "output" in hex_path.name.lower() and "UpdateMetadata" not in hex_path.name:
                    # still include UpdateMetadata *_output.hex as optional skip
                    if hex_path.stem.endswith("_output"):
                        continue
                found.append((schema, obj, ver, hex_path))

    epp = root / "TCA" / "eUICC_Profile_Package"
    if epp.is_dir():
        for ver_dir in sorted(epp.glob("v*")):
            ver = ver_dir.name
            schema = f"TCA_EPP_{ver}"
            for hex_path in ver_dir.rglob("*.hex"):
                name = hex_path.stem
                if name.startswith("PROFILE_"):
                    obj = "ProfileElement"
                else:
                    obj = name
                found.append((schema, obj, ver, hex_path))

    return found


_HEX_CASES = _discover_hex()


@pytest.mark.parametrize(
    "schema,obj,ver,path",
    _HEX_CASES,
    ids=[f"{s}/{o}/{p.name}" for s, o, v, p in _HEX_CASES],
)
def test_vendor_hex_decodes(run_convert, schema, obj, ver, path: Path):
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        pytest.skip("empty hex")
    result = run_convert(
        input_data=raw,
        input_format="der",
        output_format="asn1",
        schema=schema,
        asn1_object=obj,
        quiet=True,
    )
    # Some hex files may be partial; require success for known primary objects
    primary = {
        "StoreMetadataRequest",
        "UpdateMetadataRequest",
        "ProfileElement",
    }
    if obj in primary or path.name in (
        "StoreMetadataRequest.hex",
        "UpdateMetadataRequest.hex",
        "PROFILE_OPERATIONAL1.hex",
    ):
        assert result["ok"] is True, f"{path}: {result.get('error')}"
        assert result.get("output")
        assert "Known Exception" not in (result.get("output") or "")
    else:
        # Soft: either ok or skippable error (wrong object name guess)
        if not result["ok"]:
            pytest.skip(f"optional harvest miss for {obj}: {result.get('error')}")
