# Problems & fixes

A running log of non-obvious issues hit during development and how they were
resolved. Each entry: symptom → cause → fix. New entries at the top.

---

## #1 — LIBERO would conflict with the existing Isaac Sim env

- **Symptom (anticipated):** the machine already has a working Isaac Sim 5.1 / Isaac
  Lab 0.54 stack in `/home/nagi/work/isacc/env_isaaclab` (Python 3.11, `mujoco 3.8.1`,
  `numpy 1.26`). LIBERO pins an older `robosuite` (~1.4) and older `mujoco`/`numpy`.
- **Cause:** installing LIBERO into that env would downgrade shared deps and risk
  breaking Isaac Lab.
- **Fix:** dedicated project `.venv` (Python 3.11). LIBERO + its MuJoCo install clean
  here; the Isaac env is left untouched as the heavy P4 fallback. Documented in
  `docs/SETUP.md`.

## #2 — Python version for the project venv

- **Symptom:** `python3.10` (LIBERO's sweet spot) is not installed; `python3.12` is
  present but old `robosuite` can break on 3.12.
- **Fix:** standardised on **Python 3.11** (`python3.11` → 3.11.15), matching the
  Isaac env's interpreter and staying within robosuite's supported range. Pinned via
  `requires-python = ">=3.11,<3.12"` in `pyproject.toml`.

## #3 — Package must import without heavy deps

- **Symptom:** torch / open3d / rerun / gradio / the sim stack are installed only in
  later phases, but tests and the demo must run at P0.
- **Fix:** heavy imports are lazy (inside functions/methods), `types.py` and the
  geometry/grounding layers are numpy-only, and the heuristic grasp backend needs no
  weights. `make test` and `make demo` therefore work straight after `make setup`.

---

<!-- Template:
## #N — <short title>
- **Symptom:** ...
- **Cause:** ...
- **Fix:** ...
-->
