"""TCA eUICC Profile Package — ProfileElement encode/decode tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.profile.helpers import normalize_hex


def _epp_dir(data_root: Path, version: str) -> Path:
    return data_root / "data" / "sample_data" / "TCA" / "eUICC_Profile_Package" / version


@pytest.mark.parametrize("version", ["v3_1", "v3_2", "v3_3_1"])
def test_profile_element_der_to_asn1(data_root, epp_sample_versions, run_convert, version):
    if version not in epp_sample_versions:
        pytest.skip(f"no sample data for {version}")
    hex_path = _epp_dir(data_root, version) / "PROFILE_OPERATIONAL1.hex"
    if not hex_path.is_file():
        pytest.skip("PROFILE_OPERATIONAL1.hex missing")
    hex_data = hex_path.read_text(encoding="utf-8")
    result = run_convert(
        input_data=hex_data,
        input_format="der",
        output_format="asn1",
        schema=f"TCA_EPP_{version}",
        asn1_object="ProfileElement",
    )
    assert result["ok"], result.get("error")
    out = result["output"]
    assert out, "expected ASN.1 text output"
    assert "header" in out or "ProfileHeader" in out or "iccid" in out.lower() or "major-version" in out


@pytest.mark.parametrize("version", ["v3_1", "v3_2", "v3_3_1"])
def test_profile_element_asn1_to_der(data_root, epp_sample_versions, run_convert, version):
    if version not in epp_sample_versions:
        pytest.skip(f"no sample data for {version}")
    asn1_path = _epp_dir(data_root, version) / "PROFILE_OPERATIONAL1.asn1"
    if not asn1_path.is_file():
        pytest.skip("PROFILE_OPERATIONAL1.asn1 missing")
    asn1_data = asn1_path.read_text(encoding="utf-8")
    result = run_convert(
        input_data=asn1_data,
        input_format="asn1",
        output_format="der",
        schema=f"TCA_EPP_{version}",
        asn1_object="ProfileElement",
    )
    assert result["ok"], result.get("error")
    der_hex = normalize_hex(result["output"])
    assert len(der_hex) > 20
    assert all(c in "0123456789ABCDEF" for c in der_hex)


@pytest.mark.parametrize("version", ["v3_1", "v3_2", "v3_3_1"])
def test_profile_element_roundtrip_der(data_root, epp_sample_versions, run_convert, version):
    """DER → ASN.1 → DER should preserve hex (canonical)."""
    if version not in epp_sample_versions:
        pytest.skip(f"no sample data for {version}")
    hex_path = _epp_dir(data_root, version) / "PROFILE_OPERATIONAL1.hex"
    if not hex_path.is_file():
        pytest.skip("PROFILE_OPERATIONAL1.hex missing")
    original = normalize_hex(hex_path.read_text(encoding="utf-8"))
    schema = f"TCA_EPP_{version}"

    dec = run_convert(
        input_data=original,
        input_format="der",
        output_format="asn1",
        schema=schema,
        asn1_object="ProfileElement",
    )
    assert dec["ok"], dec.get("error")
    assert dec["output"]

    enc = run_convert(
        input_data=dec["output"],
        input_format="asn1",
        output_format="der",
        schema=schema,
        asn1_object="ProfileElement",
    )
    assert enc["ok"], enc.get("error")
    roundtrip = normalize_hex(enc["output"])
    assert roundtrip == original, (
        f"round-trip mismatch for {version}: "
        f"orig_len={len(original)} rt_len={len(roundtrip)}"
    )


@pytest.mark.parametrize("version", ["v3_1", "v3_2", "v3_3_1"])
def test_profile_element_to_base64(data_root, epp_sample_versions, run_convert, version):
    if version not in epp_sample_versions:
        pytest.skip(f"no sample data for {version}")
    hex_path = _epp_dir(data_root, version) / "PROFILE_OPERATIONAL1.hex"
    if not hex_path.is_file():
        pytest.skip("PROFILE_OPERATIONAL1.hex missing")
    result = run_convert(
        input_data=hex_path.read_text(encoding="utf-8"),
        input_format="der",
        output_format="der_as_base64",
        schema=f"TCA_EPP_{version}",
        asn1_object="ProfileElement",
    )
    assert result["ok"], result.get("error")
    assert result["output"]
    # Base64 alphabet rough check
    assert all(c.isalnum() or c in "+/=\n\r" for c in result["output"])
