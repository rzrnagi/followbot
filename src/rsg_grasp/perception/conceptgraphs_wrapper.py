"""[STUB] ConceptGraphs backbone: RGB-D frames -> open-vocab `ObjectNode`s.

This is one of the two intentional off-the-shelf wrappers. The real backend
(https://github.com/concept-graphs/concept-graphs) runs an open-vocab detector +
CLIP over posed RGB-D and fuses per-object point clouds. It is heavy and offline,
so for development we ship `toy_scene()` — a hand-built tabletop with known
geometry — which lets the entire downstream pipeline (relations -> grounding ->
grasp -> viz) run and be unit-tested with zero weights or datasets.

Implementation note (P0): wire `build_scene_graph` to ConceptGraphs in P1; keep
`toy_scene` forever as the demo/test fixture.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from rsg_grasp.perception.relations import compute_relations
from rsg_grasp.types import ObjectNode, SceneGraph


def _box(center, size, n=400, seed=0) -> np.ndarray:
    """Sample a filled axis-aligned box point cloud (stand-in for a fused object)."""
    rng = np.random.default_rng(seed)
    c = np.asarray(center, float)
    s = np.asarray(size, float)
    return c + (rng.random((n, 3)) - 0.5) * s


def toy_scene(relation_cfg: dict | None = None) -> SceneGraph:
    """A deterministic tabletop: a table with a bowl and two cups (one left, one
    right of the bowl), and a cup *inside* a box. Useful for tests and the demo.

    Layout (world frame, +x = right, +z = up):
        table at z~0; bowl center x=0; cup_left x=-0.3; cup_right x=+0.3
    """
    relation_cfg = relation_cfg or {}
    g = SceneGraph()
    g.add_node(ObjectNode(0, "table", _box([0.0, 0.0, 0.00], [1.2, 0.8, 0.04], seed=1)))
    g.add_node(ObjectNode(1, "bowl", _box([0.0, 0.0, 0.06], [0.18, 0.18, 0.08], seed=2)))
    g.add_node(ObjectNode(2, "red cup", _box([-0.30, 0.05, 0.07], [0.07, 0.07, 0.10], seed=3)))
    g.add_node(ObjectNode(3, "blue cup", _box([0.30, -0.05, 0.07], [0.07, 0.07, 0.10], seed=4)))
    g.add_node(ObjectNode(4, "cardboard box", _box([0.45, 0.30, 0.08], [0.25, 0.25, 0.16], seed=5)))
    g.add_node(ObjectNode(5, "green cup", _box([0.45, 0.30, 0.08], [0.07, 0.07, 0.10], seed=6)))
    g.relations = compute_relations(g, relation_cfg)
    return g


def build_scene_graph(rgbd_dir: str | Path, cfg: dict) -> SceneGraph:  # noqa: ARG001
    """Run ConceptGraphs over posed RGB-D and return a relation-annotated graph.

    Not yet implemented — see module docstring. Use `toy_scene()` for now.
    """
    raise NotImplementedError(
        "ConceptGraphs backbone not wired yet (P1). Use toy_scene() for development. "
        "See docs/SETUP.md for installing the real backbone."
    )
