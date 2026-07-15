"""SGP.22 StoreMetadataRequest / UpdateMetadataRequest profile-install path."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.profile.helpers import normalize_hex


def _sgp_store(data_root: Path, version: str) -> Path:
    return data_root / "data" / "sample_data" / "GSMA" / "SGP_22" / version / "StoreMetadataRequest"


def _sgp_update(data_root: Path, version: str) -> Path:
    return data_root / "data" / "sample_data" / "GSMA" / "SGP_22" / version / "UpdateMetadataRequest"


@pytest.mark.parametrize("version", ["v2_4", "v3_0_0", "v3_1"])
def test_store_metadata_der_to_asn1(data_root, sgp22_sample_versions, run_convert, version):
    if version not in sgp22_sample_versions:
        pytest.skip(f"no sample data for {version}")
    hex_path = _sgp_store(data_root, version) / "StoreMetadataRequest.hex"
    if not hex_path.is_file():
        pytest.skip("StoreMetadataRequest.hex missing")
    result = run_convert(
        input_data=hex_path.read_text(encoding="utf-8"),
        input_format="der",
        output_format="asn1",
        schema=f"GSMA_SGP_22_{version}",
        asn1_object="StoreMetadataRequest",
    )
    assert result["ok"], result.get("error")
    out = result["output"]
    assert "iccid" in out.lower() or "profileName" in out or "serviceProviderName" in out


@pytest.mark.parametrize("version", ["v2_4", "v3_0_0", "v3_1"])
def test_store_metadata_asn1_to_der_roundtrip(data_root, sgp22_sample_versions, run_convert, version):
    if version not in sgp22_sample_versions:
        pytest.skip(f"no sample data for {version}")
    hex_path = _sgp_store(data_root, version) / "StoreMetadataRequest.hex"
    if not hex_path.is_file():
        pytest.skip("StoreMetadataRequest.hex missing")
    original = normalize_hex(hex_path.read_text(encoding="utf-8"))
    schema = f"GSMA_SGP_22_{version}"
    dec = run_convert(
        input_data=original,
        input_format="der",
        output_format="asn1",
        schema=schema,
        asn1_object="StoreMetadataRequest",
    )
    assert dec.get("output"), dec.get("error")
    enc = run_convert(
        input_data=dec["output"],
        input_format="asn1",
        output_format="der",
        schema=schema,
        asn1_object="StoreMetadataRequest",
    )
    assert normalize_hex(enc["output"]) == original


@pytest.mark.parametrize("version", ["v2_4", "v3_0_0", "v3_1"])
def test_store_metadata_base64_sample(data_root, sgp22_sample_versions, run_convert, version):
    if version not in sgp22_sample_versions:
        pytest.skip(f"no sample data for {version}")
    b64 = _sgp_store(data_root, version) / "StoreMetadataRequest.base64"
    if not b64.is_file():
        pytest.skip("StoreMetadataRequest.base64 missing")
    result = run_convert(
        input_data=b64.read_text(encoding="utf-8"),
        input_format="der_as_base64",
        output_format="asn1",
        schema=f"GSMA_SGP_22_{version}",
        asn1_object="StoreMetadataRequest",
    )
    assert result.get("output"), result.get("error")


@pytest.mark.parametrize("version", ["v2_4", "v3_0_0", "v3_1"])
def test_update_metadata_der_to_asn1(data_root, sgp22_sample_versions, run_convert, version):
    if version not in sgp22_sample_versions:
        pytest.skip(f"no sample data for {version}")
    hex_path = _sgp_update(data_root, version) / "UpdateMetadataRequest.hex"
    if not hex_path.is_file():
        pytest.skip("UpdateMetadataRequest.hex missing")
    result = run_convert(
        input_data=hex_path.read_text(encoding="utf-8"),
        input_format="der",
        output_format="asn1",
        schema=f"GSMA_SGP_22_{version}",
        asn1_object="UpdateMetadataRequest",
    )
    assert result.get("output"), result.get("error")
