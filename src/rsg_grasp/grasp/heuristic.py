"""Heuristic top-down grasp — the always-available fallback backend.

Needs no weights, no GPU, no torch. It proposes a single antipodal top-down grasp
at the object's centroid, aligned to the object's shorter horizontal axis (so a
parallel jaw closes across the narrow dimension). Good enough to make the whole
pipeline runnable end-to-end and to unit-test grasp plumbing; NOT competitive with
Contact-GraspNet, and not used for reported numbers.
"""

from __future__ import annotations

import numpy as np

from rsg_grasp.types import Grasp


class HeuristicGrasp:
    def predict(
        self,
        target_points: np.ndarray,
        scene_points: np.ndarray | None = None,  # noqa: ARG002
        top_k: int = 5,  # noqa: ARG002
    ) -> list[Grasp]:
        pts = np.asarray(target_points, float)
        centroid = pts.mean(axis=0)

        # Approach straight down (-z). Choose gripper x-axis = shorter horizontal extent.
        extent = pts.max(axis=0) - pts.min(axis=0)
        close_along_x = extent[0] <= extent[1]
        gx = np.array([1.0, 0.0, 0.0]) if close_along_x else np.array([0.0, 1.0, 0.0])
        gz = np.array([0.0, 0.0, -1.0])          # approach direction
        gy = np.cross(gz, gx)
        rotation = np.column_stack([gx, gy, gz])

        width = float(min(extent[0], extent[1]) + 0.02)  # narrow dim + 2cm clearance
        # Grasp point a little above centroid, toward the top of the object.
        position = centroid.copy()
        position[2] = pts[:, 2].max() - 0.02

        return [Grasp(position=position, rotation=rotation, width=width, score=0.5)]
