"""Relational grounding should beat label-only when two same-label objects exist."""

from rsg_grasp.grounding.parse import parse_instruction
from rsg_grasp.grounding.resolve import resolve
from rsg_grasp.perception.conceptgraphs_wrapper import toy_scene
from rsg_grasp.types import RelationType


def test_parse_extracts_relation_constraint():
    q = parse_instruction("grasp the red cup to the left of the bowl")
    assert "cup" in q.target
    assert q.constraints == [(RelationType.LEFT, "bowl")]


def test_resolve_picks_left_cup_not_right():
    g = toy_scene()
    q = parse_instruction("grasp the cup to the left of the bowl")
    target = resolve(q, g, relation_required=True)
    assert target.label == "red cup"  # the one actually left of the bowl


def test_resolve_picks_right_cup():
    g = toy_scene()
    q = parse_instruction("grasp the cup to the right of the bowl")
    target = resolve(q, g, relation_required=True)
    assert target.label == "blue cup"


def test_inside_constraint_resolves_green_cup():
    g = toy_scene()
    q = parse_instruction("grasp the cup inside the box")
    target = resolve(q, g, relation_required=True)
    assert target.label == "green cup"
