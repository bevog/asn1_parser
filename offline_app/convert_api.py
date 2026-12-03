"""Thin conversion API over asn1Play DataTypeMaster."""

from __future__ import annotations

import contextlib
import io
import re
from typing import Any, Optional

from play_helpers.ph_modes_error_handling import PhErrorHandlingModes

from asn1_play.generated_code.asn1.asn1 import Asn1
from asn1_play.generated_code.asn1.asn1_versions import Asn1Versions
from asn1_play.main.data_type.data_type_master import DataTypeMaster
from asn1_play.main.helper.data import Data
from asn1_play.main.helper.formats import Formats

from offline_app.bootstrap import apply_data_paths

# Formats exposed in the offline UI (mirrors amenitypj.in/asn1Play).
INPUT_FORMATS = [
    "ascii",
    "asn1",
    "der",
    "der_as_base64",
    "der_as_byte_array",
    "der_as_byte_array_signed",
    "hex",
    "jer",
    "json",
    "txt",
]

OUTPUT_FORMATS = [
    "aper",
    "aper_ws",
    "ascii",
    "asn1",
    "ber",
    "ber_ws",
    "cer",
    "cer_ws",
    "coer",
    "coer_ws",
    "der",
    "der_as_base64",
    "der_as_byte_array",
    "der_as_byte_array_signed",
    "der_ws",
    "hex",
    "jer",
    "json",
    "oer",
    "oer_ws",
    "txt",
    "uper",
    "uper_ws",
]

_ERROR_MARKERS = (
    "Known Exception Occurred",
    "Exception Occurred",
    "invalid tag",
    "invalid text",
    "non-hexadecimal",
    "PackageNotFoundError",
    "package not found error",
)


def list_schemas() -> list[str]:
    return list(Asn1Versions._get_list_of_supported_versions())


def list_objects_for_schema(schema_name: str) -> list[str]:
    apply_data_paths()
    schema = Asn1Versions._get_asn1_version(schema_name, error_handling=True)
    if schema is None:
        return []
    with _silence_stdio():
        asn1 = Asn1(asn1_schema=schema, fetch_asn1_objects_list=True)
        return asn1.get_asn1_object_list() or []


def _resolve_format(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    name = str(name).strip()
    if "." in name:
        name = name.split(".")[-1]
    upper_map = {
        v.upper(): v
        for k, v in Formats.__dict__.items()
        if isinstance(v, str) and not k.startswith("_")
    }
    if name.upper() in upper_map:
        return upper_map[name.upper()]
    for attr, value in Formats.__dict__.items():
        if isinstance(value, str) and (attr.lower() == name.lower() or value.lower() == name.lower()):
            return value
    return name


@contextlib.contextmanager
def _silence_stdio():
    """Drop vendor remarks / git / package-metadata noise during convert."""
    sink = io.StringIO()
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        yield sink


def _looks_like_error(text: str) -> bool:
    if not text:
        return False
    lower = text.lower()
    for marker in _ERROR_MARKERS:
        if marker.lower() in lower:
            return True
    return False


def convert(
    input_data: str,
    *,
    input_format: str = Formats.DER,
    output_format: str = Formats.ASN1,
    schema: Optional[str] = None,
    asn1_object: Optional[str] = None,
    tlv_parsing_of_output: bool = False,
    re_parse_output: bool = False,
    quiet: bool = True,
) -> dict[str, Any]:
    """
    Run a single encode/decode conversion.

    Returns dict with keys: ok, output, error, input_format, output_format, schema, asn1_object.
    """
    apply_data_paths()
    in_fmt = _resolve_format(input_format) or Formats.DER
    out_fmt = _resolve_format(output_format) or Formats.ASN1

    base = {
        "input_format": in_fmt,
        "output_format": out_fmt,
        "schema": schema,
        "asn1_object": asn1_object,
    }

    if input_data is None or not str(input_data).strip():
        return {
            "ok": False,
            "output": "",
            "error": "Input data is empty.",
            **base,
        }

    asn1_element = None
    if schema or asn1_object:
        schema_obj = None
        if schema:
            schema_obj = Asn1Versions._get_asn1_version(schema, error_handling=True)
            if schema_obj is None:
                return {
                    "ok": False,
                    "output": "",
                    "error": f"Unknown ASN.1 schema: {schema}",
                    **base,
                }
        try:
            with _silence_stdio() if quiet else contextlib.nullcontext():
                asn1_element = Asn1(asn1_schema=schema_obj, asn1_object=asn1_object)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "output": "", "error": str(exc), **base}

    data = Data(
        input_data=input_data,
        input_format=in_fmt,
        output_format=out_fmt,
        asn1_element=asn1_element,
        tlv_parsing_of_output=bool(tlv_parsing_of_output),
        re_parse_output=bool(re_parse_output),
        quite_mode=True if quiet else False,
        print_input=not quiet,
        print_output=not quiet,
        print_info=not quiet,
    )

    master = DataTypeMaster()
    try:
        if quiet:
            with _silence_stdio():
                master.process_safe(PhErrorHandlingModes.CONTINUE_ON_ERROR, data=data)
                output = master.get_output_data()
        else:
            master.process_safe(PhErrorHandlingModes.CONTINUE_ON_ERROR, data=data)
            output = master.get_output_data()

        if output is None:
            output = ""
        text = str(output) if output is not None else ""

        # Engine sometimes returns exception text as "output".
        if _looks_like_error(text):
            return {
                "ok": False,
                "output": "",
                "error": text.strip(),
                **base,
            }

        return {
            "ok": True,
            "output": text,
            "error": None,
            **base,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "ok": False,
            "output": "",
            "error": str(exc),
            **base,
        }


def normalize_asn1_text(text: str) -> str:
    """Normalize ASN.1 text for golden comparisons."""
    lines = [ln.rstrip() for ln in (text or "").replace("\r\n", "\n").split("\n")]
    # Drop trailing empty lines
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)
