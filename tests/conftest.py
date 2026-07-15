"""Shared pytest fixtures for the whole suite."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from offline_app.bootstrap import apply_data_paths, project_root, test_cases_root  # noqa: E402
from offline_app.convert_api import convert, normalize_asn1_text  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _bootstrap():
    apply_data_paths()


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return project_root()


@pytest.fixture(scope="session")
def cases_dir() -> Path:
    return test_cases_root()


@pytest.fixture(scope="session")
def manifest(cases_dir: Path) -> dict:
    path = cases_dir / "manifest.yaml"
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@pytest.fixture
def run_convert():
    def _run(**kwargs):
        return convert(**kwargs)

    return _run


@pytest.fixture
def asn1_equal():
    def _eq(a: str, b: str) -> bool:
        return normalize_asn1_text(a) == normalize_asn1_text(b)

    return _eq
