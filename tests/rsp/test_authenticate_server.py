"""Golden tests for AuthenticateServer Request/Response (website match)."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "input_name,expected_name,obj",
    [
        (
            "AuthenticateServerResponse_input.txt",
            "AuthenticateServerResponse_parsed_result.txt",
            "AuthenticateServerResponse",
        ),
        (
            "AuthenticateServerRequest_input.txt",
            "AuthenticateServerRequest_parsed_result.txt",
            "AuthenticateServerRequest",
        ),
    ],
)
def test_authenticate_server_matches_website_golden(
    cases_dir: Path, run_convert, asn1_equal, input_name, expected_name, obj
):
    raw = (cases_dir / input_name).read_text(encoding="utf-8").strip()
    expected = (cases_dir / expected_name).read_text(encoding="utf-8").strip()
    result = run_convert(
        input_data=raw,
        input_format="der",
        output_format="asn1",
        schema="GSMA_SGP_22_v3_1",
        asn1_object=obj,
        quiet=True,
    )
    assert result["ok"] is True, result.get("error")
    assert result.get("error") is None
    out = result["output"]
    assert "Known Exception" not in out
    assert "fatal: not a git" not in out
    assert asn1_equal(out, expected)


def test_authenticate_server_response_cli_clean(cases_dir: Path, run_convert, capsys):
    """Ensure quiet convert does not print banners to stdout."""
    raw = (cases_dir / "AuthenticateServerResponse_input.txt").read_text(encoding="utf-8").strip()
    result = run_convert(
        input_data=raw,
        input_format="der",
        output_format="asn1",
        schema="GSMA_SGP_22_v3_1",
        asn1_object="AuthenticateServerResponse",
        quiet=True,
    )
    captured = capsys.readouterr()
    assert "Known Exception" not in captured.out
    assert "AuthenticateServerResponse;" not in captured.out or result["ok"]
    # remarks heading must not appear on stdout when quiet
    assert "* AuthenticateServerResponse" not in captured.out
    assert result["output"].lstrip().startswith("authenticateResponseOk")
