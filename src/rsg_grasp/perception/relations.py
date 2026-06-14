"""Geometry-verified spatial relations — the core of the contribution.

Instead of asking an LLM whether "the cup is on the table" (ConceptGraphs/ASHiTA
style), we *verify* each predicate from the fused geometry:

    ON      B supports A: A sits directly above B with xy-bbox overlap and a small
            vertical gap between A's bottom and B's top.
    INSIDE  A's bbox is largely contained within B's bbox (and B is the larger).
    LEFT    A's centroid is on the -axis side of B's, beyond a margin.
    RIGHT   mirror of LEFT.
    NEAR    centroid distance below a threshold (and not on/inside).

Thresholds come from configs/default.yaml -> `relations`. Everything here is pure
numpy so it imports and unit-tests without torch or a simulator.
"""

from __future__ import annotations

import numpy as np

from rsg_grasp.types import ObjectNode, Relation, RelationType, SceneGraph

# Defaults mirror configs/default.yaml so this module is usable standalone.
_DEFAULTS = {
    "near_dist": 0.25,
    "on_vertical_gap": 0.05,
    "on_xy_overlap": 0.3,
    "left_right_axis": 0,  # 0 = x
}


def _xy_overlap_ratio(a: ObjectNode, b: ObjectNode) -> float:
    """Normalised overlap of the two xy AABBs (intersection / min-area)."""
    (a_min, a_max), (b_min, b_max) = a.aabb, b.aabb
    lo = np.maximum(a_min[:2], b_min[:2])
    hi = np.minimum(a_max[:2], b_max[:2])
    inter = np.clip(hi - lo, 0, None).prod()
    area_a = (a_max[:2] - a_min[:2]).prod()
    area_b = (b_max[:2] - b_min[:2]).prod()
    denom = min(area_a, area_b)
    return float(inter / denom) if denom > 0 else 0.0


def _is_on(a: ObjectNode, b: ObjectNode, cfg: dict) -> float | None:
    """Return confidence in [0,1] if A is ON B, else None."""
    (a_min, _), (_, b_max) = a.aabb, b.aabb
    gap = a_min[2] - b_max[2]  # A's bottom vs B's top
    if -cfg["on_vertical_gap"] <= gap <= cfg["on_vertical_gap"]:
        overlap = _xy_overlap_ratio(a, b)
        if overlap >= cfg["on_xy_overlap"]:
            # Higher overlap + smaller gap => higher confidence.
            return float(min(1.0, overlap))
    return None


def _is_inside(a: ObjectNode, b: ObjectNode) -> float | None:
    """Return confidence if A is INSIDE B (A's bbox mostly within B's, B larger)."""
    (a_min, a_max), (b_min, b_max) = a.aabb, b.aabb
    contained = np.all(a_min >= b_min - 1e-3) and np.all(a_max <= b_max + 1e-3)
    vol_a = (a_max - a_min).prod()
    vol_b = (b_max - b_min).prod()
    if contained and vol_b > vol_a > 0:
        return float(min(1.0, 1.0 - vol_a / vol_b))
    return None


def compute_relations(graph: SceneGraph, cfg: dict | None = None) -> list[Relation]:
    """Compute all geometry-verified relations for the scene graph.

    Args:
        graph: scene graph with populated `nodes`.
        cfg: the `relations` block of the config (falls back to module defaults).

    Returns:
        A flat list of directed `Relation` edges.
    """
    c = {**_DEFAULTS, **(cfg or {})}
    axis = int(c["left_right_axis"])
    nodes = list(graph.nodes.values())
    rels: list[Relation] = []

    for a in nodes:
        for b in nodes:
            if a.id == b.id:
                continue

            # Containment first — it's the most specific predicate.
            if (conf := _is_inside(a, b)) is not None:
                rels.append(Relation(a.id, b.id, RelationType.INSIDE, conf))
                continue

            if (conf := _is_on(a, b, c)) is not None:
                rels.append(Relation(a.id, b.id, RelationType.ON, conf))
                continue

            # Left/right + near are symmetric-ish; emit left/right once per ordered
            # pair, near once per ordered pair (both directions kept for easy lookup).
            d = a.centroid - b.centroid
            dist = float(np.linalg.norm(d))

            if d[axis] < -0.05:
                rels.append(Relation(a.id, b.id, RelationType.LEFT, 1.0))
            elif d[axis] > 0.05:
                rels.append(Relation(a.id, b.id, RelationType.RIGHT, 1.0))

            if dist <= c["near_dist"]:
                conf = float(1.0 - dist / c["near_dist"])
                rels.append(Relation(a.id, b.id, RelationType.NEAR, conf))

    return rels
