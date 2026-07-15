"""Profile element subtype samples (e.g. PE_End)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.profile.helpers import normalize_hex


def _epp_dir(data_root: Path, version: str) -> Path:
    return data_root / "data" / "sample_data" / "TCA" / "eUICC_Profile_Package" / version


@pytest.mark.parametrize("version", ["v3_1", "v3_2", "v3_3_1"])
def test_pe_end_asn1_to_der(data_root, epp_sample_versions, run_convert, version):
    if version not in epp_sample_versions:
        pytest.skip(f"no sample data for {version}")
    pe_end = _epp_dir(data_root, version) / "PE_End.asn1"
    if not pe_end.is_file():
        pytest.skip("PE_End.asn1 missing")
    # Object name may be PE_End or PE-End depending on schema mapping.
    for obj_name in ("PE_End", "PE-End"):
        result = run_convert(
            input_data=pe_end.read_text(encoding="utf-8"),
            input_format="asn1",
            output_format="der",
            schema=f"TCA_EPP_{version}",
            asn1_object=obj_name,
        )
        if result.get("output"):
            der = normalize_hex(result["output"])
            assert len(der) >= 2
            return
    pytest.fail(f"PE_End encode failed for {version}: {result.get('error')}")


def test_pe_end_roundtrip_when_possible(data_root, epp_sample_versions, run_convert):
    version = "v3_3_1" if "v3_3_1" in epp_sample_versions else (
        epp_sample_versions[-1] if epp_sample_versions else None
    )
    if not version:
        pytest.skip("no EPP samples")
    pe_end = _epp_dir(data_root, version) / "PE_End.asn1"
    if not pe_end.is_file():
        pytest.skip("PE_End.asn1 missing")
    asn1_text = pe_end.read_text(encoding="utf-8")
    schema = f"TCA_EPP_{version}"
    enc = run_convert(
        input_data=asn1_text,
        input_format="asn1",
        output_format="der",
        schema=schema,
        asn1_object="PE_End",
    )
    assert enc.get("output"), enc.get("error")
    dec = run_convert(
        input_data=enc["output"],
        input_format="der",
        output_format="asn1",
        schema=schema,
        asn1_object="PE_End",
    )
    assert dec.get("output"), dec.get("error")
    # PE_End is tiny; ensure identification field survives
    assert "identification" in dec["output"] or "end" in dec["output"].lower()
