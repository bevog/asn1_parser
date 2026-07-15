"""Shared pure helpers for profile tests."""

from __future__ import annotations

import re


def normalize_hex(value: str) -> str:
    return re.sub(r"[^0-9A-Fa-f]", "", value or "").upper()


def normalize_asn1(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())
