"""Grasp backend interface + factory.

All backends take a target object's point cloud (and optionally the whole scene
for collision context) and return a ranked list of `Grasp`s. Swapping backends is
a one-line config change (`grasp.backend`), so Contact-GraspNet, AnyGrasp, and the
heuristic fallback are fully interchangeable downstream.
"""

from __future__ import annotations

from typing import Protocol

import numpy as np

from rsg_grasp.types import Grasp


class GraspBackend(Protocol):
    """Structural interface every grasp backend implements."""

    def predict(
        self,
        target_points: np.ndarray,
        scene_points: np.ndarray | None = None,
        top_k: int = 5,
    ) -> list[Grasp]:
        """Return up to `top_k` grasps for `target_points`, best first."""
        ...


def get_backend(name: str, cfg: dict | None = None) -> GraspBackend:
    """Instantiate a grasp backend by name (contact_graspnet | anygrasp | heuristic)."""
    cfg = cfg or {}
    name = name.lower()
    if name == "heuristic":
        from rsg_grasp.grasp.heuristic import HeuristicGrasp

        return HeuristicGrasp()
    if name == "contact_graspnet":
        from rsg_grasp.grasp.contact_graspnet import ContactGraspNetBackend

        return ContactGraspNetBackend(checkpoint=cfg.get("checkpoint"))
    if name == "anygrasp":
        from rsg_grasp.grasp.anygrasp import AnyGraspBackend

        return AnyGraspBackend()
    raise ValueError(f"unknown grasp backend {name!r} (expected contact_graspnet|anygrasp|heuristic)")
