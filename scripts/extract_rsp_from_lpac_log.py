#!/usr/bin/env python3
"""Extract authenticateServerResponse base64 blobs from LPAC logs into test_cases.

Usage:
  python scripts/extract_rsp_from_lpac_log.py test_cases/_source/some.log
"""

from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("log", type=Path)
    p.add_argument("--out-dir", type=Path, default=ROOT / "test_cases" / "rsp")
    args = p.parse_args()
    text = args.log.read_text(encoding="utf-8", errors="replace")
    matches = re.findall(r'"authenticateServerResponse"\s*:\s*"([^"]+)"', text)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for i, b64 in enumerate(matches, start=1):
        raw = base64.b64decode(b64)
        hex_str = raw.hex().upper()
        out = args.out_dir / f"AuthenticateServerResponse_from_log_{i:03d}.hex"
        out.write_text(hex_str, encoding="utf-8")
        print(f"wrote {out} ({len(hex_str)} hex chars)")
    if not matches:
        print("no authenticateServerResponse fields found", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
