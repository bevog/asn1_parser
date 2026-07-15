"""Runtime path bootstrap for vendored asn1Play sample/data locations."""

from __future__ import annotations

import os
import sys
from pathlib import Path

_BOOTSTRAPPED = False


def project_root() -> Path:
    """Return repository root (parent of offline_app/)."""
    if getattr(sys, "frozen", False):
        # PyInstaller onedir: data lives next to the executable.
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def test_cases_root() -> Path:
    """Canonical DER/ASN.1 fixture folder."""
    return project_root() / "test_cases"


def asn1play_root() -> Path:
    root = project_root()
    env = os.environ.get("ASN1PLAY_DATA_ROOT")
    candidates = []
    if env:
        candidates.append(Path(env))
    candidates.extend(
        [
            root / "vendor" / "asn1Play",
            root / "asn1Play",
            root,
        ]
    )
    if getattr(sys, "frozen", False):
        meipass = Path(getattr(sys, "_MEIPASS", root))
        candidates.extend([root, meipass])
    for candidate in candidates:
        if (candidate / "data" / "sample_data").is_dir():
            return candidate
        if (candidate / "asn1_play").is_dir() and (candidate / "data").is_dir():
            return candidate
    return root / "vendor" / "asn1Play"


def _silence_noisy_side_effects() -> None:
    """Reduce git / version noise when the tree is not a full git checkout."""
    # Discourage git subprocess noise if play_helpers probes the environment.
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    # Windows: point git at a non-repo to fail fast silently when patched callers use it.
    # (We primarily suppress via convert_api stdout/stderr redirect.)
    try:
        from play_helpers import ph_git  # type: ignore

        if hasattr(ph_git, "PhGit"):
            # Soft-patch: avoid subprocess git when no .git directory exists.
            root = project_root()
            if not (root / ".git").is_dir() and not (asn1play_root() / ".git").is_dir():

                def _empty_summary(*_a, **_k):
                    return ""

                def _empty_detail(*_a, **_k):
                    return {}

                for name in (
                    "get_git_summary",
                    "get_git_info",
                    "get_git_info_detailed",
                    "git_summary",
                ):
                    if hasattr(ph_git.PhGit, name):
                        setattr(ph_git.PhGit, name, staticmethod(_empty_summary))
    except Exception:
        pass


def apply_data_paths() -> Path:
    """Point asn1Play Folders helper at the vendored data tree."""
    global _BOOTSTRAPPED
    root = asn1play_root()
    # Ensure package imports resolve when frozen or run from repo root.
    for path in (
        str(root),
        str(project_root() / "vendor" / "playHelpers"),
        str(project_root() / "vendor" / "tlvPlay"),
        str(project_root()),
    ):
        if path and path not in sys.path and Path(path).is_dir():
            sys.path.insert(0, path)

    from asn1_play.main.helper.folders import Folders

    Folders.top_folder_path = [str(root)]
    os.environ.setdefault("ASN1PLAY_DATA_ROOT", str(root))

    if not _BOOTSTRAPPED:
        _silence_noisy_side_effects()
        _BOOTSTRAPPED = True
    return root
