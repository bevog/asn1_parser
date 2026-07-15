"""BoundProfilePackage and related SGP.22 profile package object availability."""

from offline_app.convert_api import list_objects_for_schema, list_schemas


def test_bound_profile_package_type_exists_in_sgp22():
    schemas = [s for s in list_schemas() if s.startswith("GSMA_SGP_22_v3")]
    assert schemas
    found = False
    for schema in schemas:
        objects = list_objects_for_schema(schema)
        if "BoundProfilePackage" in objects:
            found = True
            break
    assert found, "BoundProfilePackage not found in any SGP.22 v3 schema"


def test_profile_info_types_exist():
    schema = "GSMA_SGP_22_v3_1"
    if schema not in list_schemas():
        schema = next(s for s in list_schemas() if s.startswith("GSMA_SGP_22_"))
    objects = list_objects_for_schema(schema)
    # Profile-related RSP types used during install / list
    for name in ("ProfileInfo", "StoreMetadataRequest", "ProfileInstallationResult"):
        assert name in objects, f"missing {name} in {schema}"
