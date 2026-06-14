"""Task-completion rate — full high-level task in sim (LIBERO). Phase P4.

A task counts as complete when every decomposed subtask's grasp is produced AND
(in the closed loop) executed successfully in LIBERO. Until sim/execute.py is
wired, `evaluate_offline()` scores completion as "all subtasks produced an
executable grasp on the correct object", which is the P3 proxy reported in RESULTS.
"""

from __future__ import annotations

from dataclasses import dataclass

from rsg_grasp.pipeline import run_task
from rsg_grasp.types import SceneGraph


@dataclass
class TaskExample:
    instruction: str
    graph: SceneGraph
    gold_target_ids: list[int]  # ordered gold targets


def evaluate_offline(examples: list[TaskExample], cfg: dict) -> float:
    """Fraction of tasks whose subtasks all grounded+grasped the correct objects."""
    if not examples:
        return 0.0
    complete = 0
    for ex in examples:
        # run_task mutates a copy-like graph (removes grasped nodes); use a fresh one.
        results = run_task(ex.instruction, ex.graph, cfg)
        got = [r.target.id for r in results if r.success and r.target is not None]
        complete += int(got == ex.gold_target_ids)
    return complete / len(examples)
