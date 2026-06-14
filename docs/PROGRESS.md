# Progress log

Reverse-chronological. One entry per working session. Keep it honest — what landed,
what's next, what's blocked.

---

## 2026-06-14 — P0 scaffold complete

**Done**
- Repository scaffolded with `src/` layout, packaged as `rsg-grasp` (editable install).
- Shared data model (`types.py`): `ObjectNode / SceneGraph / Relation / Grasp / Subtask`.
- **Geometry-verified relations** (`perception/relations.py`) implemented: on / inside /
  left / right / near, with config-driven thresholds. Unit-tested against a toy scene.
- **Relational grounding** (`grounding/parse.py`, `resolve.py`) implemented: rule-based
  parser + relation-constrained resolution. Unit-tested (picks the correct cup by relation).
- **Hierarchy** (`hierarchy/decompose.py`): Anthropic-backed decomposition, capped at
  `max_subtasks`, degrades to single-subtask without an API key.
- **Grasp backends**: interface + factory + working heuristic fallback; Contact-GraspNet
  and AnyGrasp stubbed behind the same interface.
- **Pipeline** (`pipeline.py`): `run_subtask` core + `run_task` hierarchy loop with
  between-step graph updates.
- **Demo** (`demo/app.py`): Gradio toy-scene demo, runs with zero weights; CLI fallback.
- **Eval** (`eval/`): referring accuracy (+ relational subset), offline task completion,
  ablation runner that emits a Markdown table.
- Docs: SETUP (with this machine's MuJoCo/Isaac Sim paths), ARCHITECTURE, PROBLEMS, RESULTS.
- Tooling: Makefile, pyproject, requirements split (base/grasp/sim), `.gitignore`, MIT license.

**Decisions**
- Dedicated `.venv` (Python 3.11), isolated from the Isaac env — see PROBLEMS #1.
- Contact-GraspNet as primary grasp backend (fully open); AnyGrasp optional (SDK).

**Next (P1)**
- Wire ConceptGraphs `build_scene_graph()` and Contact-GraspNet `predict()`.
- Add OCID-VLG loader; produce the first real referring-accuracy number.

---

<!-- Template:
## YYYY-MM-DD — <phase> <one-line>
**Done** / **Decisions** / **Next** / **Blocked**
-->
