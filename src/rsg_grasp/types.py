"""Shared data model for the whole pipeline.

Every module speaks in these types: perception emits a `SceneGraph` of
`ObjectNode`s + `Relation`s; grounding consumes it and returns a target node;
grasp backends return `Grasp`s; the hierarchy layer emits `Subtask`s.

Kept dependency-light (numpy only) so it imports without torch/sim installed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import numpy as np


class RelationType(str, Enum):
    """The spatial relations we verify from geometry (see perception/relations.py)."""

    ON = "on"
    INSIDE = "inside"
    LEFT = "left"
    RIGHT = "right"
    NEAR = "near"


@dataclass
class ObjectNode:
    """One open-vocabulary object in the 3D scene graph."""

    id: int
    label: str                          # open-vocab text label, e.g. "ceramic mug"
    points: np.ndarray                  # (N, 3) world-frame point cloud of the object
    score: float = 1.0                  # detector confidence
    clip_feature: np.ndarray | None = None  # optional open-vocab embedding

    @property
    def centroid(self) -> np.ndarray:
        return self.points.mean(axis=0)

    @property
    def aabb(self) -> tuple[np.ndarray, np.ndarray]:
        """Axis-aligned bounding box as (min_xyz, max_xyz)."""
        return self.points.min(axis=0), self.points.max(axis=0)


@dataclass
class Relation:
    """A directed, geometry-verified edge: `subject` <type> `object`.

    Read as "subject is <type> object", e.g. (mug) ON (table), (mug) LEFT (bowl).
    `confidence` reflects how cleanly the geometry satisfied the predicate.
    """

    subject_id: int
    object_id: int
    type: RelationType
    confidence: float = 1.0


@dataclass
class SceneGraph:
    """Open-vocab object nodes + geometry-verified relation edges."""

    nodes: dict[int, ObjectNode] = field(default_factory=dict)
    relations: list[Relation] = field(default_factory=list)

    def add_node(self, node: ObjectNode) -> None:
        self.nodes[node.id] = node

    def remove_node(self, node_id: int) -> None:
        """Used after a successful grasp: drop the object and its dangling edges."""
        self.nodes.pop(node_id, None)
        self.relations = [
            r for r in self.relations if node_id not in (r.subject_id, r.object_id)
        ]

    def nodes_by_label(self, label: str) -> list[ObjectNode]:
        q = label.lower()
        return [n for n in self.nodes.values() if q in n.label.lower()]

    def relations_of(self, subject_id: int) -> list[Relation]:
        return [r for r in self.relations if r.subject_id == subject_id]


@dataclass
class Grasp:
    """A 6-DoF parallel-jaw grasp in the world frame."""

    position: np.ndarray                # (3,) grasp-point translation
    rotation: np.ndarray                # (3, 3) gripper orientation
    width: float                        # opening width (m)
    score: float = 1.0                  # backend quality score
    executable: bool | None = None      # set by the P2 executability filter

    def as_matrix(self) -> np.ndarray:
        """4x4 homogeneous pose."""
        T = np.eye(4)
        T[:3, :3] = self.rotation
        T[:3, 3] = self.position
        return T


@dataclass
class Subtask:
    """One ordered step from the hierarchy layer, e.g. 'grasp the cup on the left'."""

    index: int
    instruction: str                    # natural-language referring expression
    done: bool = False
