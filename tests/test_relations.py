"""Geometry-verified relations should match the known toy-scene layout."""

from rsg_grasp.perception.conceptgraphs_wrapper import toy_scene
from rsg_grasp.types import RelationType


def _has(graph, subj_label, rel, obj_label):
    name = {nid: nd.label for nid, nd in graph.nodes.items()}
    return any(
        name[r.subject_id] == subj_label and name[r.object_id] == obj_label and r.type == rel
        for r in graph.relations
    )


def test_cup_left_and_right_of_bowl():
    g = toy_scene()
    assert _has(g, "red cup", RelationType.LEFT, "bowl")
    assert _has(g, "blue cup", RelationType.RIGHT, "bowl")


def test_bowl_on_table():
    g = toy_scene()
    assert _has(g, "bowl", RelationType.ON, "table")


def test_green_cup_inside_box():
    g = toy_scene()
    assert _has(g, "green cup", RelationType.INSIDE, "cardboard box")


def test_remove_node_drops_dangling_edges():
    g = toy_scene()
    before = len(g.relations)
    g.remove_node(2)  # red cup
    assert 2 not in g.nodes
    assert all(2 not in (r.subject_id, r.object_id) for r in g.relations)
    assert len(g.relations) < before
