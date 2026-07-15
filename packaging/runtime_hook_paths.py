"""Ensure frozen app can import offline_app and locate bundled data."""

import os
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    base = Path(sys.executable).resolve().parent
    # Meipass holds extracted/bundled package data for onedir as well.
    meipass = Path(getattr(sys, "_MEIPASS", base))
    for p in (str(base), str(meipass)):
        if p not in sys.path:
            sys.path.insert(0, p)
    os.environ.setdefault("ASN1PLAY_DATA_ROOT", str(base))
