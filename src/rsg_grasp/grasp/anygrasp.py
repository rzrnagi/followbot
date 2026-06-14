"""[STUB] AnyGrasp backend — OPTIONAL, NON-FREE alternative to Contact-GraspNet.

AnyGrasp often produces higher-quality grasps but ships under a separate SDK
license that requires registering for a key (https://github.com/graspnet/anygrasp_sdk).
It is therefore optional and not the default. Same interface as the others.
"""

from __future__ import annotations

import numpy as np

from rsg_grasp.types import Grasp


class AnyGraspBackend:
    def __init__(self) -> None:
        self._sdk = None

    def predict(
        self,
        target_points: np.ndarray,
        scene_points: np.ndarray | None = None,
        top_k: int = 5,
    ) -> list[Grasp]:
        raise NotImplementedError(
            "AnyGrasp requires the licensed SDK and is not wired. Use the default "
            "grasp.backend=contact_graspnet, or grasp.backend=heuristic. See docs/SETUP.md."
        )
