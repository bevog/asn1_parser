"""Offline Flask UI for ASN1 Play (no internet required)."""

from __future__ import annotations

import threading
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from offline_app.bootstrap import apply_data_paths
from offline_app.convert_api import (
    INPUT_FORMATS,
    OUTPUT_FORMATS,
    convert,
    list_objects_for_schema,
    list_schemas,
)
from offline_app.sample_catalog import load_samples

_HERE = Path(__file__).resolve().parent


def create_app() -> Flask:
    apply_data_paths()
    app = Flask(
        __name__,
        template_folder=str(_HERE / "templates"),
        static_folder=str(_HERE / "static"),
    )
    app.config["TEMPLATES_AUTO_RELOAD"] = True

    @app.get("/")
    def index():
        samples = load_samples()
        return render_template(
            "index.html",
            schemas=list_schemas(),
            input_formats=INPUT_FORMATS,
            output_formats=OUTPUT_FORMATS,
            sample_ids=list(samples.keys()),
        )

    @app.get("/api/health")
    def api_health():
        return jsonify({"ok": True, "service": "asn1play-offline"})

    @app.get("/api/schemas")
    def api_schemas():
        return jsonify(list_schemas())

    @app.get("/api/objects")
    def api_objects():
        schema = request.args.get("schema", "")
        return jsonify(list_objects_for_schema(schema))

    @app.get("/api/samples")
    def api_samples():
        return jsonify(load_samples())

    @app.get("/api/samples/<path:sample_id>")
    def api_sample(sample_id: str):
        samples = load_samples()
        if sample_id not in samples:
            return jsonify({"error": "unknown sample"}), 404
        return jsonify(samples[sample_id])

    @app.post("/api/convert")
    def api_convert():
        payload = request.get_json(force=True, silent=True) or {}
        result = convert(
            payload.get("input_data") or "",
            input_format=payload.get("input_format") or "der",
            output_format=payload.get("output_format") or "asn1",
            schema=payload.get("asn1_schema") or None,
            asn1_object=payload.get("asn1_object") or None,
            tlv_parsing_of_output=bool(payload.get("tlv_parsing_of_output")),
            re_parse_output=bool(payload.get("re_parse_output")),
            quiet=True,
        )
        status = 200 if result.get("ok") else 400
        return jsonify(result), status

    return app


def run_server(host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True) -> None:
    app = create_app()
    url = f"http://{host}:{port}/"

    if open_browser:
        def _open():
            try:
                webbrowser.open(url)
            except Exception:
                pass

        threading.Timer(0.8, _open).start()

    print(f"ASN1 Play offline UI: {url}")
    print("Press Ctrl+C to stop.")
    # threaded=True so convert requests don't block the UI.
    app.run(host=host, port=port, debug=False, threaded=True, use_reloader=False)


if __name__ == "__main__":
    run_server()
