"""Schema version discovery tests."""

from offline_app.convert_api import list_objects_for_schema, list_schemas


def test_supported_schemas_include_families():
    schemas = list_schemas()
    assert schemas, "expected non-empty schema list"
    assert any(s.startswith("GSMA_SGP_22_") for s in schemas)
    assert any(s.startswith("GSMA_SGP_32_") for s in schemas)
    assert any(s.startswith("TCA_EPP_") for s in schemas)


def test_tca_epp_profile_element_object_listed():
    schemas = [s for s in list_schemas() if s.startswith("TCA_EPP_")]
    assert schemas
    # Latest-ish SAIP schema with samples
    preferred = "TCA_EPP_v3_3_1" if "TCA_EPP_v3_3_1" in schemas else schemas[-1]
    objects = list_objects_for_schema(preferred)
    assert "ProfileElement" in objects
    assert "PE_End" in objects or "PE-End" in objects or any("End" in o for o in objects)


def test_sgp22_store_metadata_object_listed():
    schemas = [s for s in list_schemas() if s.startswith("GSMA_SGP_22_")]
    preferred = "GSMA_SGP_22_v3_1" if "GSMA_SGP_22_v3_1" in schemas else schemas[-1]
    objects = list_objects_for_schema(preferred)
    assert "StoreMetadataRequest" in objects
    assert "UpdateMetadataRequest" in objects
