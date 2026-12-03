"""CLI helpers and offline Flask API smoke tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from offline_app import __version__
from offline_app.cli_entry import build_parser, main
from offline_app.convert_api import convert
from offline_app.server import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_cli_parser_version():
    parser = build_parser()
    with pytest.raises(SystemExit) as exc:
        parser.parse_args(["--version"])
    assert exc.value.code == 0


def test_cli_list_schemas(capsys):
    code = main(["--list-schemas"])
    assert code == 0
    out = capsys.readouterr().out
    assert "GSMA_SGP_22_v3_1" in out


def test_convert_rejects_empty_input():
    result = convert("", schema="GSMA_SGP_22_v3_1", asn1_object="Certificate")
    assert result["ok"] is False
    assert "empty" in (result.get("error") or "").lower()


def test_api_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["ok"] is True


def test_api_schemas(client):
    res = client.get("/api/schemas")
    assert res.status_code == 200
    schemas = res.get_json()
    assert isinstance(schemas, list)
    assert "GSMA_SGP_22_v3_1" in schemas


def test_api_objects(client):
    res = client.get("/api/objects", query_string={"schema": "GSMA_SGP_22_v3_1"})
    assert res.status_code == 200
    objects = res.get_json()
    assert isinstance(objects, list)
    assert "AuthenticateServerResponse" in objects


def test_api_convert_auth_server(client, cases_dir: Path):
    raw = (cases_dir / "AuthenticateServerResponse_input.txt").read_text(encoding="utf-8").strip()
    res = client.post(
        "/api/convert",
        json={
            "input_data": raw,
            "input_format": "der",
            "output_format": "asn1",
            "asn1_schema": "GSMA_SGP_22_v3_1",
            "asn1_object": "AuthenticateServerResponse",
        },
    )
    assert res.status_code == 200
    body = res.get_json()
    assert body["ok"] is True
    assert body["output"].lstrip().startswith("authenticateResponseOk")


def test_api_convert_empty_input(client):
    res = client.post("/api/convert", json={"input_data": "   "})
    assert res.status_code == 400
    body = res.get_json()
    assert body["ok"] is False


def test_index_renders(client):
    res = client.get("/")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "ASN1 Play" in html
    assert "btnCopy" in html
    assert "objectFilter" in html
    assert __version__
