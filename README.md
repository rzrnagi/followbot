<h1 align="center">RSG-Grasp</h1>
<p align="center"><b>Relation-aware, executable task hierarchies on an open-vocabulary 3D scene graph — grounded all the way down to 6-DoF grasps.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11-blue.svg" alt="python">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="license">
  <img src="https://img.shields.io/badge/status-WIP%20(P0)-orange.svg" alt="status">
</p>

> **"clear the three cups off the desk"** → an LLM splits it into 2–3 ordered subtasks → each subtask is a *referring grasp* through one de-risked core:
> **ConceptGraphs scene graph → geometry-verified relations → grounding → Contact-GraspNet → execute (LIBERO).**

A high-level instruction is decomposed into ordered subtasks; each subtask grounds a referring expression ("the cup *to the left of* the bowl") against a 3D scene graph whose spatial relations are **verified from geometry, not guessed by an LLM**, then produces a 6-DoF grasp and executes it in simulation.

---

## Why this exists (the research angle)

| Source | Gives | Lacks |
|---|---|---|
| **ASHiTA** (CVPR'25) | task→subtask hierarchy on a 3D scene graph | no relations, no executability *(its own stated limits)* |
| **ConceptGraphs** | open-vocab object-centric 3D scene graph | flat (no task layer), LLM-guessed relations |
| **RSG-Grasp (this repo)** | hierarchy **+** open-vocab backbone **+** geometry-verified relations **+** grasp-level executability | — |

**Contribution:** an *executable, relation-aware task hierarchy* on an open-vocab 3D scene graph — exactly the two things ASHiTA admits it cannot do (relations + executability), made actionable down to grasps.

Full design rationale: [`Scene_Graph_Grasping_Plan.md`](Scene_Graph_Grasping_Plan.md) · [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## The pipeline

```
"clear the cups off the desk"
        │  hierarchy/decompose.py   (LLM, capped at 2–3 subtasks)
        ▼
[grasp cup #1] → [grasp cup #2] → [grasp cup #3]
        │  each subtask runs the SAME core:
        ▼
  perception/conceptgraphs_wrapper.py   RGB-D → open-vocab object nodes
  perception/relations.py               geometry-verified on/inside/left/near edges
  grounding/{parse,resolve}.py          referring expression → target node
  grasp/contact_graspnet.py             target points → 6-DoF grasp
  sim/execute.py                        reach → close → lift → success? → update graph
```

---

## Quickstart

> Requires Linux, an NVIDIA GPU (tested: RTX 5070 Ti, CUDA 12.8), and Python 3.11.
> Full, machine-specific setup (incl. where MuJoCo / Isaac Sim live on this box): [`docs/SETUP.md`](docs/SETUP.md).

```bash
# 1. Create the dedicated venv and install the package (editable)
make setup                 # -> .venv/  (Python 3.11, isolated from the Isaac env)
source .venv/bin/activate

# 2. Smoke-test the parts that need no heavy weights/datasets
make test                  # runs unit tests (geometry relations, grounding)
python -m rsg_grasp.demo.app --demo-scene toy   # launches the Gradio demo on a toy scene

# 3. (later) pull datasets + model weights
bash scripts/download_data.sh
```

Heavy backends (Contact-GraspNet weights, ConceptGraphs, LIBERO sim) are **optional add-ons** installed per-phase — the toy pipeline runs without them. See [`docs/SETUP.md`](docs/SETUP.md).

---

## Repository layout

```
src/rsg_grasp/
├── types.py            # ObjectNode / SceneGraph / Relation / Grasp  (the shared data model)
├── perception/         # RGB-D → scene graph  (+ geometry-verified relations)
├── grounding/          # referring expression → target node
├── hierarchy/          # high-level task → 2–3 ordered subtasks (LLM)
├── grasp/              # 6-DoF grasp backends (Contact-GraspNet | AnyGrasp | heuristic)
├── sim/                # LIBERO closed-loop execution
├── demo/               # Gradio UI + Open3D/rerun visualisation
└── eval/               # referring accuracy, task completion, ablation runner
configs/                # YAML config (default.yaml)
scripts/                # env setup + dataset download
tests/                  # unit tests
docs/                   # SETUP, ARCHITECTURE, PROGRESS, PROBLEMS, RESULTS
data/                   # datasets (git-ignored; see data/README.md)
```

Two files are intentional `[stub]` wrappers around off-the-shelf parts (ConceptGraphs, Contact-GraspNet); everything else — relations, grounding, hierarchy, demo, eval — is the contribution and is implemented here.

---

## Datasets & environments

| Purpose | Used | Notes |
|---|---|---|
| Scene-graph backbone | **ConceptGraphs** | open-vocab, zero-train |
| 6-DoF grasp | **Contact-GraspNet** (primary) · AnyGrasp (optional) | CGN is fully open; AnyGrasp needs an SDK license |
| Referring-grasp eval | **OCID-VLG / OCID-Ref** | cluttered tabletop, real RGB-D |
| Grasp-quality eval | **GraspNet-1Billion** | |
| Closed-loop sim | **LIBERO** (MuJoCo) | start with `LIBERO-Spatial`; Isaac Lab is the heavy fallback |

Phases P1–P2 are static RGB-D (no simulator). Sim is only needed for the P4 closed-loop demo.

---

## Results

Headline numbers and the ablation table live in **[`docs/RESULTS.md`](docs/RESULTS.md)** and are updated as each phase lands.

| Config | Subtask acc | Relational-subset acc | Task completion |
|---|---|---|---|
| flat referring grasp (no hierarchy) | _tbd_ | _tbd_ | n/a |
| + LLM hierarchy, LLM-guessed relations | _tbd_ | _tbd_ | _tbd_ |
| + **geometry-verified relations** (ours) | _tbd_ | _tbd_ | _tbd_ |
| + **executability filtering** (ours) | _tbd_ | _tbd_ | _tbd_ |

*Target: geometry-verified relations win the relational subset; the hierarchy lifts task completion over single-step baselines.*

---

## Project documentation

- [`docs/SETUP.md`](docs/SETUP.md) — environment, GPU, where MuJoCo/Isaac Sim live, per-phase installs
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — modules, data model, design decisions
- [`docs/PROGRESS.md`](docs/PROGRESS.md) — phase-by-phase progress log
- [`docs/PROBLEMS.md`](docs/PROBLEMS.md) — bugs hit & how they were fixed
- [`docs/RESULTS.md`](docs/RESULTS.md) — numbers, plots, ablations

## Roadmap

- [ ] **P0** — setup: scaffold, venv, viewer skeleton *(in progress)*
- [ ] **P1** — grasp core + first demo (single instruction → ground → grasp → 3D viz)
- [ ] **P2** — geometry-verified relations + executability filter + ablation *(the contribution)*
- [ ] **P3** — LLM hierarchy layer (loop core per subtask, graph updates)
- [ ] **P4** — closed loop in LIBERO + write-up

## License

MIT (this repo). Third-party components keep their own licenses; AnyGrasp in particular is **not** MIT — see [`LICENSE`](LICENSE) and [`docs/SETUP.md`](docs/SETUP.md).
