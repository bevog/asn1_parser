"""Tier C: ensure critical RSP + Profile objects exist in schemas."""

from __future__ import annotations

from offline_app.convert_api import list_objects_for_schema, list_schemas

# Wire-relevant RSP PDUs for profile download / install
CRITICAL_RSP = [
    "AuthenticateServerRequest",
    "AuthenticateServerResponse",
    "AuthenticateClientRequest",
    "AuthenticateClientResponseEs9",
    "StoreMetadataRequest",
    "UpdateMetadataRequest",
    "PrepareDownloadRequest",
    "PrepareDownloadResponseOk",
    "BoundProfilePackage",
    "GetBoundProfilePackageRequest",
    "GetBoundProfilePackageResponse",
    "ProfileInstallationResult",
    "CancelSessionRequest",
    "CancelSessionResponse",
    "HandleNotification",
    "NotificationMetadata",
    "EUICCInfo1",
    "EUICCInfo2",
    "GetEuiccChallengeResponse",
    "ProfileInfo",
    "Certificate",
    "InitiateAuthenticationRequest",
    "InitiateAuthenticationResponse",
]

CRITICAL_PROFILE = [
    "ProfileElement",
    "ProfileHeader",
    "PE_End",
    "PE_MF",
    "PE_USIM",
    "PE_ISIM",
    "PE_Application",
    "PE_SecurityDomain",
    "PE_PINCodes",
    "PE_PUKCodes",
    "PE_AKAParameter",
    "PE_GenericFileManagement",
]


def test_schemas_include_sgp22_and_epp():
    schemas = list_schemas()
    assert any(s.startswith("GSMA_SGP_22_") for s in schemas)
    assert any(s.startswith("TCA_EPP_") for s in schemas)
    assert "GSMA_SGP_22_v3_1" in schemas
    assert "TCA_EPP_v3_3_1" in schemas


def test_critical_rsp_objects_present():
    objects = set(list_objects_for_schema("GSMA_SGP_22_v3_1"))
    missing = [n for n in CRITICAL_RSP if n not in objects]
    assert not missing, f"Missing RSP objects: {missing}"


def test_critical_profile_objects_present():
    objects = set(list_objects_for_schema("TCA_EPP_v3_3_1"))
    missing = [n for n in CRITICAL_PROFILE if n not in objects]
    assert not missing, f"Missing Profile objects: {missing}"


def test_full_object_lists_non_empty():
    assert len(list_objects_for_schema("GSMA_SGP_22_v3_1")) >= 100
    assert len(list_objects_for_schema("TCA_EPP_v3_3_1")) >= 40
