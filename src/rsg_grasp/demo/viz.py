"""Scene-graph + grasp visualisation (Open3D / rerun).

Kept import-safe: heavy viz libs are imported lazily inside functions so the demo
and tests import even when open3d/rerun aren't present. `scene_summary()` is a
pure-text fallback used by the Gradio UI and CLI.
"""

from __future__ import annotations

from rsg_grasp.types import Grasp, ObjectNode, SceneGraph


def scene_summary(graph: SceneGraph) -> str:
    """Human-readable scene-graph dump (nodes + relation edges)."""
    lines = ["Nodes:"]
    for n in graph.nodes.values():
        c = n.centroid
        lines.append(f"  [{n.id}] {n.label:<16} @ ({c[0]:+.2f}, {c[1]:+.2f}, {c[2]:+.2f})")
    lines.append("Relations:")
    name = {nid: nd.label for nid, nd in graph.nodes.items()}
    for r in graph.relations:
        s, o = name.get(r.subject_id, r.subject_id), name.get(r.object_id, r.object_id)
        lines.append(f"  {s} --{r.type.value}({r.confidence:.2f})--> {o}")
    return "\n".join(lines)


def log_to_rerun(graph: SceneGraph, target: ObjectNode | None, grasp: Grasp | None) -> None:
    """Stream the scene graph + grasp to a rerun viewer (no-op if rerun missing)."""
    try:
        import numpy as np
        import rerun as rr
    except ImportError:
        return
    rr.init("rsg_grasp", spawn=True)
    for n in graph.nodes.values():
        color = (255, 80, 80) if (target and n.id == target.id) else (160, 160, 160)
        rr.log(f"scene/{n.label}_{n.id}", rr.Points3D(n.points, colors=color))
    if grasp is not None:
        rr.log("grasp", rr.Points3D(grasp.position[None, :], colors=(80, 255, 80)))
        rr.log("grasp/pose", rr.Transform3D(translation=grasp.position, mat3x3=grasp.rotation))
    _ = np  # silence unused when rerun present but numpy unused otherwise
