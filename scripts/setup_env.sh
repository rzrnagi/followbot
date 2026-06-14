#!/usr/bin/env bash
# Create the dedicated RSG-Grasp venv and install the core package.
# This is what `make setup` calls. Safe to re-run.
#
# It intentionally does NOT touch /home/nagi/work/isacc/env_isaaclab — that heavy
# Isaac Sim env stays untouched. Heavy backends (Contact-GraspNet, LIBERO) are
# installed per-phase by the user; see docs/SETUP.md.
set -euo pipefail

PYTHON="${PYTHON:-python3.11}"
VENV="${VENV:-.venv}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "ERROR: $PYTHON not found. Install Python 3.11 (3.10–3.11 recommended for LIBERO)." >&2
  exit 1
fi

echo ">> Creating venv at $VENV ($("$PYTHON" --version))"
"$PYTHON" -m venv "$VENV"
"$VENV/bin/pip" install --upgrade pip
echo ">> Installing rsg-grasp (editable, with dev extras)"
"$VENV/bin/pip" install -e ".[dev]"

cat <<EOF

✓ Done.
  Activate:        source $VENV/bin/activate
  Run tests:       make test
  Toy demo:        make demo
  Heavy backends:  see docs/SETUP.md  (Contact-GraspNet, ConceptGraphs, LIBERO)
EOF
