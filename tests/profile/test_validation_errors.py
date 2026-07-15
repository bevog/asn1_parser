"""Validation / error-path coverage for profile parsing."""


def test_empty_input_does_not_crash(run_convert):
    result = run_convert(
        input_data="",
        input_format="der",
        output_format="asn1",
        schema="TCA_EPP_v3_3_1",
        asn1_object="ProfileElement",
    )
    # Empty input may yield empty output or error; must not raise.
    assert "output" in result
    assert "ok" in result


def test_malformed_hex_profile_element(run_convert):
    result = run_convert(
        input_data="ZZZZ not hex",
        input_format="der",
        output_format="asn1",
        schema="TCA_EPP_v3_3_1",
        asn1_object="ProfileElement",
    )
    # Engine reports known exceptions in output text rather than raising.
    assert "output" in result
    out = (result.get("output") or "") + (result.get("error") or "")
    assert (
        result.get("error")
        or result.get("output") == ""
        or not result.get("ok")
        or "Exception" in out
        or "non-hexadecimal" in out
        or "error" in out.lower()
    )


def test_wrong_object_type_store_as_profile(data_root, sgp22_sample_versions, run_convert):
    version = "v3_1" if "v3_1" in sgp22_sample_versions else sgp22_sample_versions[-1]
    hex_path = (
        data_root
        / "data"
        / "sample_data"
        / "GSMA"
        / "SGP_22"
        / version
        / "StoreMetadataRequest"
        / "StoreMetadataRequest.hex"
    )
    # Intentionally decode StoreMetadata DER as ProfileElement (wrong type)
    result = run_convert(
        input_data=hex_path.read_text(encoding="utf-8"),
        input_format="der",
        output_format="asn1",
        schema="TCA_EPP_v3_3_1",
        asn1_object="ProfileElement",
    )
    assert "output" in result


def test_unknown_schema_reported(run_convert):
    result = run_convert(
        input_data="00",
        input_format="der",
        output_format="asn1",
        schema="NOT_A_REAL_SCHEMA",
        asn1_object="ProfileElement",
    )
    assert result["ok"] is False
    assert "Unknown ASN.1 schema" in (result.get("error") or "")
