"""Drive DER parse coverage from test_cases/manifest.yaml."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml


def _load_manifest() -> dict:
    root = Path(__file__).resolve().parents[2]
    return yaml.safe_load((root / "test_cases" / "manifest.yaml").read_text(encoding="utf-8"))


def pytest_generate_tests(metafunc):
    data = _load_manifest()
    if "manifest_case" in metafunc.fixturenames:
        cases = data.get("cases") or []
        metafunc.parametrize(
            "manifest_case",
            cases,
            ids=[c.get("id", f"case{i}") for i, c in enumerate(cases)],
        )
    if "synth_case" in metafunc.fixturenames:
        cases = data.get("synthetic") or []
        metafunc.parametrize(
            "synth_case",
            cases,
            ids=[c.get("id", f"synth{i}") for i, c in enumerate(cases)],
        )


def test_manifest_case_decode(cases_dir: Path, run_convert, asn1_equal, manifest_case: dict):
    input_rel = manifest_case["input"]
    path = cases_dir / input_rel
    assert path.is_file(), f"missing fixture {path}"
    raw = path.read_text(encoding="utf-8").strip()
    fmt = manifest_case.get("format") or "der"
    out_fmt = manifest_case.get("output_format") or "asn1"
    result = run_convert(
        input_data=raw,
        input_format=fmt,
        output_format=out_fmt,
        schema=manifest_case.get("schema"),
        asn1_object=manifest_case.get("object"),
        quiet=True,
    )
    assert result["ok"] is True, f"{manifest_case.get('id')}: {result.get('error')}"
    assert result.get("output"), f"{manifest_case.get('id')}: empty output"
    assert "Known Exception" not in result["output"]

    expected_rel = manifest_case.get("expected")
    if expected_rel:
        expected = (cases_dir / expected_rel).read_text(encoding="utf-8").strip()
        assert asn1_equal(result["output"], expected), f"{manifest_case.get('id')} golden mismatch"


def test_synthetic_roundtrip(cases_dir: Path, run_convert, synth_case: dict):
    template = cases_dir / synth_case["template"]
    assert template.is_file(), template
    asn1_text = template.read_text(encoding="utf-8")
    schema = synth_case["schema"]
    obj = synth_case["object"]

    enc = run_convert(
        input_data=asn1_text,
        input_format="asn1",
        output_format="der",
        schema=schema,
        asn1_object=obj,
        quiet=True,
    )
    assert enc["ok"] is True, f"{synth_case['id']} encode: {enc.get('error')}"
    assert enc.get("output"), f"{synth_case['id']} empty DER"

    dec = run_convert(
        input_data=enc["output"],
        input_format="der",
        output_format="asn1",
        schema=schema,
        asn1_object=obj,
        quiet=True,
    )
    assert dec["ok"] is True, f"{synth_case['id']} decode: {dec.get('error')}"
    assert dec.get("output")
    assert "Known Exception" not in dec["output"]
