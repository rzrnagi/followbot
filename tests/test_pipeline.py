"""End-to-end core: instruction -> grounding -> grasp, on the toy scene."""

from rsg_grasp.perception.conceptgraphs_wrapper import toy_scene
from rsg_grasp.pipeline import run_subtask, run_task

CFG = {
    "grounding": {"relation_required": True},
    "grasp": {"backend": "heuristic", "top_k": 5, "executability_filter": True},
    "hierarchy": {"enabled": False, "max_subtasks": 3},
    "relations": {},
}


def test_run_subtask_produces_grasp_on_correct_object():
    g = toy_scene()
    res = run_subtask("grasp the cup to the left of the bowl", g, CFG)
    assert res.success
    assert res.target.label == "red cup"
    assert res.grasp is not None
    assert res.grasp.executable is True


def test_run_task_without_hierarchy_is_single_subtask():
    g = toy_scene()
    results = run_task("grasp the red cup", g, CFG)
    assert len(results) == 1
    assert results[0].success
    # grasped object is removed from the scene graph
    assert results[0].target.id not in g.nodes
