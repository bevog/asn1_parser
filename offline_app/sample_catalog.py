"""Built-in offline samples for the local UI (profile + RSP from test_cases + vendor)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from offline_app.bootstrap import apply_data_paths, test_cases_root


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").strip()


def _from_manifest() -> dict[str, dict[str, Any]]:
    samples: dict[str, dict[str, Any]] = {}
    cases_dir = test_cases_root()
    manifest_path = cases_dir / "manifest.yaml"
    if not manifest_path.is_file():
        return samples
    data = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    for case in data.get("cases") or []:
        inp = cases_dir / case["input"]
        if not inp.is_file():
            continue
        fmt = case.get("format") or "der"
        out_fmt = case.get("output_format") or "asn1"
        label = case.get("description") or case.get("id")
        key = f"{case.get('family', 'case').upper()}: {label}"
        samples[key] = {
            "input_data": _read(inp),
            "input_format": fmt,
            "output_format": out_fmt,
            "asn1_schema": case.get("schema") or "",
            "asn1_object": case.get("object") or "",
            "tlv_parsing_of_output": False,
        }
    return samples


def load_samples() -> dict[str, dict[str, Any]]:
    """Return ordered sample id -> payload for UI dropdown."""
    root = apply_data_paths()
    samples: dict[str, dict[str, Any]] = {}

    # Prefer curated test_cases manifest (includes AuthenticateServer goldens).
    samples.update(_from_manifest())

    epp = root / "data" / "sample_data" / "TCA" / "eUICC_Profile_Package"
    for version_dir in sorted(epp.glob("v*")):
        ver = version_dir.name
        hex_file = version_dir / "PROFILE_OPERATIONAL1.hex"
        schema = f"TCA_EPP_{ver}"
        if hex_file.is_file():
            key = f"TCA ProfileElement DER→ASN.1 ({ver})"
            if key not in samples:
                samples[key] = {
                    "input_data": _read(hex_file),
                    "input_format": "der",
                    "output_format": "asn1",
                    "asn1_schema": schema,
                    "asn1_object": "ProfileElement",
                    "tlv_parsing_of_output": False,
                }

    sgp22 = root / "data" / "sample_data" / "GSMA" / "SGP_22"
    for version_dir in sorted(sgp22.glob("v*")):
        ver = version_dir.name
        schema = f"GSMA_SGP_22_{ver}"
        store_hex = version_dir / "StoreMetadataRequest" / "StoreMetadataRequest.hex"
        if store_hex.is_file():
            key = f"SGP.22 StoreMetadataRequest DER→ASN.1 ({ver})"
            if key not in samples:
                samples[key] = {
                    "input_data": _read(store_hex),
                    "input_format": "der",
                    "output_format": "asn1",
                    "asn1_schema": schema,
                    "asn1_object": "StoreMetadataRequest",
                    "tlv_parsing_of_output": False,
                }

    samples["ASCII → HEX"] = {
        "input_data": "Welcome To AsnPlay !!!",
        "input_format": "ascii",
        "output_format": "hex",
        "asn1_schema": "",
        "asn1_object": "",
        "tlv_parsing_of_output": False,
    }
    return samples


def sample_ids() -> list[str]:
    return list(load_samples().keys())
