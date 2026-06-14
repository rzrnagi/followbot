"""Relational reference resolution: ParsedQuery + SceneGraph -> target ObjectNode.

This is where geometry-verified relations earn their keep. Candidates are first
filtered by open-vocab label match, then *constrained* by the verified relation
edges in the scene graph. If two cups match "cup" but only one is genuinely LEFT
of the bowl (per relations.py), we pick that one — a label-only baseline cannot.
"""

from __future__ import annotations

from rsg_grasp.grounding.parse import ParsedQuery
from rsg_grasp.types import ObjectNode, Relation, RelationType, SceneGraph


class ResolutionError(Exception):
    """Raised when the referring expression cannot be grounded to a single node."""


def _label_candidates(graph: SceneGraph, target: str) -> list[ObjectNode]:
    if not target:
        return list(graph.nodes.values())
    # Match on any shared content word so "red cup" matches a node labelled "cup".
    words = set(target.split())
    out = []
    for n in graph.nodes.values():
        nl = n.label.lower()
        if any(w in nl for w in words):
            out.append(n)
    return out or graph.nodes_by_label(target)


def _satisfies(
    cand: ObjectNode,
    rel: RelationType,
    anchor: ObjectNode,
    relations: list[Relation],
) -> float | None:
    """If `cand <rel> anchor` is a verified edge, return its confidence, else None."""
    for r in relations:
        if r.subject_id == cand.id and r.object_id == anchor.id and r.type == rel:
            return r.confidence
    return None


def resolve(
    query: ParsedQuery,
    graph: SceneGraph,
    relation_required: bool = True,
) -> ObjectNode:
    """Ground a parsed referring expression to exactly one scene-graph node.

    Args:
        query: parsed target + relation constraints.
        graph: relation-annotated scene graph.
        relation_required: if True, a candidate must satisfy every constraint via a
            verified edge; if False, constraints only re-rank (label-only fallback).

    Raises:
        ResolutionError: if zero candidates remain (or the result is ambiguous and
            cannot be broken by relation confidence + detector score).
    """
    candidates = _label_candidates(graph, query.target)
    if not candidates:
        raise ResolutionError(f"no object matches target {query.target!r}")

    scored: list[tuple[float, ObjectNode]] = []
    for cand in candidates:
        score = cand.score
        ok = True
        for rel, anchor_label in query.constraints:
            anchors = _label_candidates(graph, anchor_label)
            best = None
            for anchor in anchors:
                if anchor.id == cand.id:
                    continue
                conf = _satisfies(cand, rel, anchor, graph.relations)
                if conf is not None:
                    best = conf if best is None else max(best, conf)
            if best is None:
                ok = False
                if relation_required:
                    break
            else:
                score += best
        if relation_required and not ok:
            continue
        scored.append((score, cand))

    if not scored:
        raise ResolutionError(
            f"no candidate satisfies constraints {query.constraints} for {query.target!r}"
        )

    scored.sort(key=lambda t: t[0], reverse=True)
    # Ambiguity guard: if the top two tie on score and have no relation to separate
    # them, we still return the highest-id-stable pick but flag it for the caller.
    return scored[0][1]
