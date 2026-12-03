"""CLI entry for offline Asn1Play (also used by PyInstaller)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running as script from repo root
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from offline_app import __version__  # noqa: E402
from offline_app.bootstrap import apply_data_paths  # noqa: E402
from offline_app.convert_api import convert, list_objects_for_schema, list_schemas  # noqa: E402

_EPILOG = """examples:
  # Local web UI (default)
  python -m offline_app.cli_entry --web --no-browser

  # Decode AuthenticateServerResponse DER → ASN.1
  python -m offline_app.cli_entry --cli \\
    -i @test_cases/AuthenticateServerResponse_input.txt \\
    --input-format der --output-format asn1 \\
    --schema GSMA_SGP_22_v3_1 --object AuthenticateServerResponse

  # List schemas / objects
  python -m offline_app.cli_entry --list-schemas
  python -m offline_app.cli_entry --list-objects GSMA_SGP_22_v3_1
"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="Asn1Play",
        description="Offline ASN.1 Encoder / Decoder / Validator (GSMA SGP.22/32, TCA SAIP).",
        epilog=_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--version", action="version", version=f"Asn1Play offline {__version__}")
    p.add_argument("--web", action="store_true", help="Start local offline web UI (default if no convert flags).")
    p.add_argument("--cli", action="store_true", help="Force CLI convert mode.")
    p.add_argument("--no-browser", action="store_true", help="With --web, do not open a browser.")
    p.add_argument("--host", default="127.0.0.1", help="Web bind host (default 127.0.0.1).")
    p.add_argument("--port", type=int, default=8765, help="Web bind port (default 8765).")
    p.add_argument("--list-schemas", action="store_true", help="Print supported ASN.1 schema versions.")
    p.add_argument("--list-objects", metavar="SCHEMA", help="Print ASN.1 objects for a schema.")
    p.add_argument("--input", "-i", help="Input string, or @path to read a file.")
    p.add_argument("--input-format", default="der", help="Input format (default: der).")
    p.add_argument("--output-format", default="asn1", help="Output format (default: asn1).")
    p.add_argument("--schema", help="ASN.1 schema, e.g. TCA_EPP_v3_3_1 or GSMA_SGP_22_v3_1.")
    p.add_argument("--object", dest="asn1_object", help="ASN.1 object name, e.g. ProfileElement.")
    p.add_argument("--tlv", action="store_true", help="TLV-parse DER output when possible.")
    p.add_argument("--re-parse", action="store_true", help="Re-parse output (flip encode/decode).")
    p.add_argument("--json", action="store_true", help="Emit result as JSON.")
    return p


def _read_input(value: str) -> str:
    if value.startswith("@"):
        return Path(value[1:]).read_text(encoding="utf-8", errors="replace")
    path = Path(value)
    if path.is_file():
        return path.read_text(encoding="utf-8", errors="replace")
    return value


def main(argv: list[str] | None = None) -> int:
    apply_data_paths()
    args = build_parser().parse_args(argv)

    if args.list_schemas:
        for name in list_schemas():
            print(name)
        return 0

    if args.list_objects:
        for name in list_objects_for_schema(args.list_objects):
            print(name)
        return 0

    wants_convert = bool(args.input) or args.cli
    if not wants_convert and not args.web:
        # Default UX: start local UI (double-click friendly).
        args.web = True

    if args.web and not wants_convert:
        from offline_app.server import run_server

        run_server(host=args.host, port=args.port, open_browser=not args.no_browser)
        return 0

    if not args.input:
        print("error: --input is required for CLI convert mode", file=sys.stderr)
        return 2

    result = convert(
        _read_input(args.input),
        input_format=args.input_format,
        output_format=args.output_format,
        schema=args.schema,
        asn1_object=args.asn1_object,
        tlv_parsing_of_output=args.tlv,
        re_parse_output=args.re_parse,
        quiet=True,
    )
    if args.json:
        # Pure JSON on stdout for tooling; no banners.
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("ok") else 1

    if not result.get("ok"):
        err = result.get("error") or "conversion failed"
        print(err, file=sys.stderr)
        return 1

    # Website-like clean result only.
    print(result.get("output") or "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
