"""[STUB] Contact-GraspNet backend — the primary 6-DoF grasp generator.

Fully open-source, no license gate. Wraps the maintained PyTorch port
(https://github.com/elchun/contact_graspnet_pytorch): it takes a point cloud and
predicts dense 6-DoF grasps with confidence scores.

Wiring (P1):
  1. install per requirements/grasp.txt + docs/SETUP.md
  2. load the checkpoint in __init__
  3. in predict(): run the network on `target_points` (optionally masked within
     `scene_points` for collision context), convert outputs to `Grasp`, sort by
     score, return top_k.

Until wired, this raises a clear error so config mistakes surface immediately;
set grasp.backend=heuristic to run the pipeline without it.
"""

from __future__ import annotations

import numpy as np

from rsg_grasp.types import Grasp


class ContactGraspNetBackend:
    def __init__(self, checkpoint: str | None = None) -> None:
        self.checkpoint = checkpoint
        self._net = None  # lazily loaded in P1

    def predict(
        self,
        target_points: np.ndarray,
        scene_points: np.ndarray | None = None,
        top_k: int = 5,
    ) -> list[Grasp]:
        raise NotImplementedError(
            "Contact-GraspNet not wired yet (P1). Install it (requirements/grasp.txt, "
            "docs/SETUP.md) and implement predict(), or set grasp.backend=heuristic."
        )
