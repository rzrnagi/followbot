"""End-to-end orchestration: the de-risked core, plus the optional hierarchy loop.

`run_subtask` is the single core every subtask runs:
    parse -> resolve (relational grounding) -> grasp -> (executability filter)

`run_task` adds the thin hierarchy layer on top: decompose -> loop the core per
subtask -> update the scene graph between steps. With hierarchy disabled it is just
the core run once, which keeps P1 and P3 sharing the exact same code path.
"""

from __future__ import annotations

from dataclasses import dataclass

from rsg_grasp.grasp.base import get_backend
from rsg_grasp.grounding.parse import parse_instruction
from rsg_grasp.grounding.resolve import resolve
from rsg_grasp.hierarchy.decompose import decompose
from rsg_grasp.types import Grasp, ObjectNode, SceneGraph, Subtask


@dataclass
class SubtaskResult:
    subtask: Subtask
    target: ObjectNode | None
    grasp: Grasp | None
    success: bool
    error: str | None = None


def _filter_executable(grasps: list[Grasp], cfg: dict) -> list[Grasp]:
    """P2 executability filter placeholder: keep grasps flagged executable.

    Real reachability/collision checks land with sim/execute.py (P2/P4). For now,
    if the filter is on we mark all as executable=True so the flag flows through;
    backends that set `executable` explicitly are respected.
    """
    if not cfg.get("executability_filter", False):
        return grasps
    out = []
    for g in grasps:
        if g.executable is None:
            g.executable = True
        if g.executable:
            out.append(g)
    return out


def run_subtask(instruction: str, graph: SceneGraph, cfg: dict) -> SubtaskResult:
    """Run the grasp core for a single referring instruction."""
    st = Subtask(index=0, instruction=instruction)
    try:
        query = parse_instruction(instruction)
        target = resolve(
            query, graph, relation_required=cfg.get("grounding", {}).get("relation_required", True)
        )
    except Exception as e:  # grounding failure
        return SubtaskResult(st, None, None, success=False, error=str(e))

    grasp_cfg = cfg.get("grasp", {})
    backend = get_backend(grasp_cfg.get("backend", "heuristic"), grasp_cfg)
    scene_pts = None
    grasps = backend.predict(
        target.points, scene_points=scene_pts, top_k=grasp_cfg.get("top_k", 5)
    )
    grasps = _filter_executable(grasps, grasp_cfg)
    if not grasps:
        return SubtaskResult(st, target, None, success=False, error="no executable grasp")

    return SubtaskResult(st, target, grasps[0], success=True)


def run_task(instruction: str, graph: SceneGraph, cfg: dict) -> list[SubtaskResult]:
    """Decompose (if hierarchy enabled) and run the core per subtask, updating the graph."""
    subtasks = decompose(instruction, cfg.get("hierarchy", {}))
    results: list[SubtaskResult] = []
    for st in subtasks:
        res = run_subtask(st.instruction, graph, cfg)
        res.subtask = st
        results.append(res)
        if res.success and res.target is not None:
            # Simulate completion: remove the grasped object so later subtasks see
            # an updated scene (mirrors the closed-loop graph update).
            graph.remove_node(res.target.id)
    return results
