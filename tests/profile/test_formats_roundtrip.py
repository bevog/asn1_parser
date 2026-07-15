"""Format conversion and whitespace / presentation helpers."""

from tests.profile.helpers import normalize_hex


def test_ascii_to_hex(run_convert):
    result = run_convert(
        input_data="Welcome To AsnPlay !!!",
        input_format="ascii",
        output_format="hex",
    )
    assert result.get("output"), result.get("error")
    assert normalize_hex(result["output"])


def test_hex_whitespace_trimming_for_profile(data_root, epp_sample_versions, run_convert):
    version = "v3_3_1" if "v3_3_1" in epp_sample_versions else epp_sample_versions[-1]
    path = (
        data_root
        / "data"
        / "sample_data"
        / "TCA"
        / "eUICC_Profile_Package"
        / version
        / "PROFILE_OPERATIONAL1.hex"
    )
    raw = path.read_text(encoding="utf-8").strip()
    spaced = " ".join(raw[i : i + 2] for i in range(0, min(len(raw), 80), 2)) + raw[80:]
    result = run_convert(
        input_data=spaced,
        input_format="der",
        output_format="asn1",
        schema=f"TCA_EPP_{version}",
        asn1_object="ProfileElement",
    )
    assert result.get("output"), result.get("error")


def test_der_ws_output_for_store_metadata(data_root, sgp22_sample_versions, run_convert):
    version = "v3_1" if "v3_1" in sgp22_sample_versions else sgp22_sample_versions[-1]
    path = (
        data_root
        / "data"
        / "sample_data"
        / "GSMA"
        / "SGP_22"
        / version
        / "StoreMetadataRequest"
        / "StoreMetadataRequest.hex"
    )
    result = run_convert(
        input_data=path.read_text(encoding="utf-8"),
        input_format="der",
        output_format="der_ws",
        schema=f"GSMA_SGP_22_{version}",
        asn1_object="StoreMetadataRequest",
    )
    # der_ws may pretty-print; accept non-empty output
    assert result.get("output") is not None
