# Architecture

## Principle

A **de-risked grasp core** built from off-the-shelf parts, with a **thin additive
hierarchy** on top. Every layer is independently runnable, so a weak upper layer
never sinks the project (see `Scene_Graph_Grasping_Plan.md` §6–7).

## Data flow

```
instruction (str)
   │
   ▼  hierarchy/decompose.py        (LLM, capped at max_subtasks; degrades to 1 subtask)
[Subtask, Subtask, ...]
   │  for each subtask: pipeline.run_subtask
   ▼
perception/conceptgraphs_wrapper → SceneGraph(nodes)         RGB-D → open-vocab objects
perception/relations.py          → SceneGraph(+relations)    geometry-verified edges
   │
grounding/parse.py     → ParsedQuery(target, constraints)    NL → target NP + relation
grounding/resolve.py   → ObjectNode                          relational reference resolution
   │
grasp/<backend>.py     → [Grasp, ...]                        6-DoF grasps (CGN | AnyGrasp | heuristic)
pipeline._filter_executable → [Grasp]                        P2 executability filter
   │
sim/execute.py         → bool (success)                      LIBERO reach/close/lift (P4)
   │
SceneGraph.remove_node(target)                               update graph, next subtask
```

## The shared data model (`types.py`)

Every module speaks `ObjectNode`, `SceneGraph`, `Relation`, `Grasp`, `Subtask`.
Pure-numpy, so it imports without torch or a simulator — which is why the geometry,
grounding, and pipeline layers are unit-testable with zero weights.

## Where the contribution lives

| Module | Off-the-shelf? | Role |
|---|---|---|
| `perception/conceptgraphs_wrapper.py` | **stub wrapper** | RGB-D → open-vocab nodes |
| `grasp/contact_graspnet.py` | **stub wrapper** | points → 6-DoF grasps |
| `perception/relations.py` | **ours** | geometry-verified on/inside/left/near |
| `grounding/{parse,resolve}.py` | **ours** | relational reference resolution |
| `hierarchy/decompose.py` | **ours** | task → ordered subtasks |
| `eval/*` | **ours** | referring acc + relational subset + ablation |

The two stubs are the only black boxes; the relation/grounding/hierarchy/eval code
— the research — is fully implemented here.

## Key design decisions

- **Geometry-verified relations, not LLM-guessed.** `relations.py` derives every
  edge from fused geometry (bbox overlap, vertical support, centroid offset). This
  is the wedge against ASHiTA/ConceptGraphs and the thing the ablation isolates.
- **Backends behind one interface.** `grasp/base.py:get_backend` makes
  Contact-GraspNet / AnyGrasp / heuristic swappable by config. The heuristic backend
  needs no weights, so the pipeline is always runnable.
- **Graceful degradation everywhere.** No API key → hierarchy collapses to a single
  subtask; no grasp weights → heuristic backend; no sim → offline completion proxy.
  P1 and P3 share the exact same `run_subtask` code path.
- **`relation_required` toggle** is the ablation knob: True = geometry-verified
  grounding (ours); False = label-only baseline.
