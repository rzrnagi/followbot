"""[STUB] Closed-loop grasp execution in LIBERO (MuJoCo). Phase P4.

Given a `Grasp` (world frame) and a LIBERO environment, drive the Franka Panda
end-effector: reach -> close -> lift, then read the task's success predicate.

Notes for wiring (P4), grounded in this machine's setup:
  * LIBERO runs on robosuite + MuJoCo, installed into THIS project's .venv
    (requirements/sim.txt) — NOT the Isaac env at /home/nagi/work/isacc.
  * Start with suite `libero_spatial` (config: sim.suite) — it varies spatial
    arrangements, directly exercising the relational grounding.
  * Use controller OSC_POSE (end-effector pose) so a 6-DoF Grasp maps to actions
    with minimal conversion.
  * Isaac Lab is the heavy alternative (full scene control) — only if LIBERO's
    fixed scenes become limiting. See docs/SETUP.md.
"""

from __future__ import annotations

from rsg_grasp.types import Grasp


def execute_grasp(env, grasp: Grasp, cfg: dict) -> bool:  # noqa: ANN001
    """Execute one grasp in a LIBERO env; return True on task success.

    Not implemented yet (P4). Until then, P1-P3 evaluate grounding + grasp quality
    offline (eval/) and treat a produced executable grasp as 'completed' in the
    pipeline's graph-update step.
    """
    raise NotImplementedError(
        "LIBERO closed-loop execution is P4. Install per requirements/sim.txt and "
        "docs/SETUP.md, then implement reach/close/lift with OSC_POSE control."
    )
