# Setup

Machine-specific install guide. Phased so you only install what each phase needs.

## This machine (verified)

| Component | Detail |
|---|---|
| GPU | NVIDIA GeForce RTX 5070 Ti, 16 GB |
| Driver / CUDA | 590.48.01 / CUDA 12.8 (torch `2.7.0+cu128`) |
| OS | Linux 6.17 |
| Python for this project | **3.11** (3.10 not installed; 3.12 risky for old robosuite) |

### Where the heavy robotics stacks already live (do **not** reuse them)

| Stack | Location | Notes |
|---|---|---|
| **MuJoCo** | `/home/nagi/work/isacc/env_isaaclab/` (venv, `mujoco 3.8.1`) | pip pkg inside the Isaac venv |
| **Isaac Sim** | `/home/nagi/Documents/Kit/apps/Isaac-Sim/` + pip `isaacsim 5.1.0.0` in `env_isaaclab` | full 5.1 install |
| **Isaac Lab** | `/home/nagi/work/isacc/IsaacLab/` (`isaaclab 0.54.3`, editable) | |
| Isaac venv | `/home/nagi/work/isacc/env_isaaclab/` (Python 3.11) | **leave untouched** |

> **Why a separate venv?** LIBERO pins an older `robosuite` (~1.4) and specific
> `mujoco`/`numpy` versions that conflict with the Isaac Sim stack in `env_isaaclab`.
> Installing LIBERO there risks breaking a working Isaac setup. This project uses its
> own `.venv/`; LIBERO pulls a fresh MuJoCo as a dependency. Isaac Lab remains the
> heavy P4 fallback, used from its own env.

## P0 — core (do this now)

```bash
make setup                 # creates .venv (Python 3.11), pip install -e ".[dev]"
source .venv/bin/activate
make test                  # geometry/grounding/pipeline unit tests
make demo                  # Gradio toy-scene demo (no weights needed)
```

Configure secrets (only needed once you enable the LLM hierarchy):
```bash
cp .env.example .env       # add ANTHROPIC_API_KEY
```

## P1 — grasp core (Contact-GraspNet + ConceptGraphs)

```bash
source .venv/bin/activate
# Torch (CUDA 12.8 build matching the driver):
pip install torch==2.7.0 torchvision==0.22.0 --index-url https://download.pytorch.org/whl/cu128

# Contact-GraspNet (PyTorch port):
git clone https://github.com/elchun/contact_graspnet_pytorch data/third_party/contact_graspnet_pytorch
pip install -e data/third_party/contact_graspnet_pytorch
# drop weights into data/checkpoints/contact_graspnet/  (see that repo's README)

# ConceptGraphs backbone (open-vocab detector + CLIP):
#   https://github.com/concept-graphs/concept-graphs  — follow upstream install
```
Then implement `predict()` in `src/rsg_grasp/grasp/contact_graspnet.py` and
`build_scene_graph()` in `src/rsg_grasp/perception/conceptgraphs_wrapper.py`.
Set `grasp.backend: contact_graspnet` in `configs/default.yaml`.

## P1–P2 — eval datasets

- **OCID-VLG / OCID-Ref** (referring grasp): https://github.com/gtziafas/OCID-VLG → `data/datasets/OCID-VLG/`
- **GraspNet-1Billion** (grasp AP): https://graspnet.net/datasets.html → `data/datasets/graspnet/`

## P4 — closed-loop sim (LIBERO)

```bash
source .venv/bin/activate
pip install -r requirements/sim.txt
git clone https://github.com/Lifelong-Robot-Learning/LIBERO data/third_party/LIBERO
pip install -e data/third_party/LIBERO
```
Recommended start: `sim.suite: libero_spatial`, `sim.controller: OSC_POSE`. Then
implement `execute_grasp()` in `src/rsg_grasp/sim/execute.py`.

**Heavy alternative — Isaac Lab.** Only if LIBERO's fixed scenes become limiting
(you need to reconstruct OCID-style clutter). Use the existing
`/home/nagi/work/isacc/env_isaaclab` env; do not install Isaac into this `.venv`.

## Licensing

- This repo: MIT.
- **AnyGrasp**: separate SDK license, key required — optional, not default.
- Contact-GraspNet, ConceptGraphs, robosuite, LIBERO: upstream licenses apply.
