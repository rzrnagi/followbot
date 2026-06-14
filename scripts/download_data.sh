#!/usr/bin/env bash
# Fetch datasets + model weights into data/ (all git-ignored).
# Run from an activated venv. Each block is independent — comment out what you don't need yet.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA="$ROOT/data"
mkdir -p "$DATA/datasets" "$DATA/checkpoints" "$DATA/third_party"

echo "Targets land in: $DATA  (git-ignored)"
echo

# --- OCID-VLG / OCID-Ref (referring-grasp eval, P1–P2) -----------------------
# Manual download (license gate). See:
#   https://github.com/gtziafas/OCID-VLG
# Expected layout: data/datasets/OCID-VLG/...
echo "[ ] OCID-VLG        -> data/datasets/OCID-VLG   (manual; see script comments)"

# --- GraspNet-1Billion (grasp-quality eval) ----------------------------------
#   https://graspnet.net/datasets.html
echo "[ ] GraspNet-1B     -> data/datasets/graspnet   (manual; large)"

# --- Contact-GraspNet weights (PyTorch port) ---------------------------------
#   git clone https://github.com/elchun/contact_graspnet_pytorch \
#     "$DATA/third_party/contact_graspnet_pytorch"
#   pip install -e "$DATA/third_party/contact_graspnet_pytorch"
#   # then drop checkpoints into data/checkpoints/contact_graspnet/
echo "[ ] Contact-GraspNet weights -> data/checkpoints/contact_graspnet"

# --- LIBERO (closed-loop sim, P4) --------------------------------------------
#   git clone https://github.com/Lifelong-Robot-Learning/LIBERO \
#     "$DATA/third_party/LIBERO" && pip install -e "$DATA/third_party/LIBERO"
echo "[ ] LIBERO          -> data/third_party/LIBERO   (clone + pip install -e)"

echo
echo "Nothing auto-downloaded yet — most sources are license-gated. Uncomment the"
echo "blocks you need. See docs/SETUP.md for per-phase instructions."
