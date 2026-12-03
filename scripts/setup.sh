#!/usr/bin/env bash
# One-time developer setup (requires Python 3.9+ and network for pip once).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  echo "Creating .venv..."
  python3 -m venv .venv
fi

PYTHON="$ROOT/.venv/bin/python"
PIP="$ROOT/.venv/bin/pip"

"$PYTHON" -m pip install --upgrade pip
"$PIP" install -r "$ROOT/requirements-dev.txt"
"$PIP" install -e "$ROOT/vendor/playHelpers" --no-build-isolation
"$PIP" install -e "$ROOT/vendor/tlvPlay" --no-build-isolation
"$PIP" install -e "$ROOT/vendor/asn1Play" --no-build-isolation

echo ""
echo "Setup complete."
echo "  UI:    .venv/bin/python -m offline_app.cli_entry --web"
echo "  Tests: .venv/bin/python -m pytest tests -v"
echo "  Build: packaging/build.ps1  (Windows portable EXE)"
