"""Shared fixtures for profile ASN.1 parse tests."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from offline_app.bootstrap import apply_data_paths, asn1play_root  # noqa: E402
from offline_app.convert_api import convert  # noqa: E402
from tests.profile.helpers import normalize_asn1, normalize_hex  # noqa: E402, F401


@pytest.fixture(scope="session", autouse=True)
def _bootstrap_paths():
    apply_data_paths()


@pytest.fixture(scope="session")
def data_root() -> Path:
    return asn1play_root()


@pytest.fixture(scope="session")
def epp_sample_versions(data_root: Path) -> list[str]:
    base = data_root / "data" / "sample_data" / "TCA" / "eUICC_Profile_Package"
    return sorted(p.name for p in base.glob("v*") if p.is_dir())


@pytest.fixture(scope="session")
def sgp22_sample_versions(data_root: Path) -> list[str]:
    base = data_root / "data" / "sample_data" / "GSMA" / "SGP_22"
    return sorted(p.name for p in base.glob("v*") if p.is_dir())


@pytest.fixture
def run_convert():
    def _run(**kwargs):
        return convert(**kwargs)

    return _run
