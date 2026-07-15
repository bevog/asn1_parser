# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec: offline Asn1Play web + CLI (onedir)."""

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

SPECDIR = Path(SPECPATH).resolve()
ROOT = SPECDIR.parent
ASN1 = ROOT / "vendor" / "asn1Play"
OFFLINE = ROOT / "offline_app"

datas = []
binaries = []
hiddenimports = []

# Bundle sample data next to the app (used by UI samples + Folders helper).
datas.append((str(ASN1 / "data"), "data"))
datas.append((str(OFFLINE / "templates"), "offline_app/templates"))
datas.append((str(OFFLINE / "static"), "offline_app/static"))

for pkg in ("asn1_play", "play_helpers", "tlv_play", "pycrate", "flask", "jinja2", "ruamel"):
    try:
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception:
        hiddenimports += collect_submodules(pkg)

hiddenimports += [
    "offline_app",
    "offline_app.server",
    "offline_app.cli_entry",
    "offline_app.convert_api",
    "offline_app.bootstrap",
    "offline_app.sample_catalog",
    "incremental",
    "click",
    "twisted",
    "pandas",
    "psutil",
    "tzlocal",
    "Crypto",
]

block_cipher = None

a = Analysis(
    [str(OFFLINE / "cli_entry.py")],
    pathex=[str(ROOT), str(ASN1), str(ROOT / "vendor" / "playHelpers"), str(ROOT / "vendor" / "tlvPlay")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[str(SPECDIR / "runtime_hook_paths.py")],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Asn1Play",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Asn1PlayStandalone",
)
