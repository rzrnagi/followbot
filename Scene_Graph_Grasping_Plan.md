# Hierarchical Language-Conditioned Grasping on a 3D Scene Graph
### Working name: **RSG-Grasp (C)**

> **"clear the three cups off the desk"** → LLM splits it into 2–3 ordered subtasks → each subtask is a **referring grasp** through one de-risked core (ConceptGraphs scene graph → geometry-verified relations → AnyGrasp → execute). Hierarchy on top, proven grasp core underneath.

**Design rule:** the grasp core can't fail (off-the-shelf parts); the hierarchy is a *thin additive layer*. So the floor is "a working, benchmarked, demo-able system," and the hierarchy is what makes it fancy + research-worthy.

---

## 1. The loop

```
High-level instruction: "clear the cups off the desk"
        │  LLM task decomposition (cap at 2–3 subtasks)
        ▼
Subtask list:  [grasp cup #1] → [grasp cup #2] → [grasp cup #3]
        │  each subtask runs the SAME core:
        ▼
  ┌─ ConceptGraphs 3D scene graph (open-vocab nodes)
  ├─ geometry-verified relations (on / inside / left / near)
  ├─ relational grounding → target node
  ├─ AnyGrasp / Contact-GraspNet → 6-DoF grasp
  └─ (sim) reach → close → lift → success/fail → update graph, next subtask
```

---

## 2. Research value (the ASHiTA fusion you asked about)

| Source | Gives | Lacks |
|---|---|---|
| **ASHiTA** (CVPR'25) | task→subtask hierarchy grounded to a 3D scene graph | **no relations**, coarse word bank, **no executability** (its own stated limits) |
| **ConceptGraphs** | open-vocab object-centric 3D scene graph | flat (no task layer), LLM-guessed relations |
| **RSG-Grasp (C)** | hierarchy **+** open-vocab backbone **+** geometry-verified relations **+** grasp-level executability | — |

Carved contribution: **an executable, relation-aware task hierarchy on an open-vocab 3D scene graph** — i.e. exactly the two things ASHiTA admits it can't do (relations + executability), made actionable down to grasps. Evaluate on the **relational subset** + **task completion** where flat/relation-free baselines fail.

---

## 3. Demo (the money shot)

Gradio web app + Open3D/rerun 3D viewer. Speak/type a high-level instruction, watch it:
1. **Decompose** — subtask list appears (hierarchy is visible).
2. **Ground** — 3D scene graph with labeled nodes + colored relation edges; current subtask's target glows.
3. **Grasp** — gripper mesh on target; arm animates reach→lift (sim).
4. **Advance** — graph updates (object removed), next subtask.

**Left-vs-right contrast** (your teaser figure + ablation in one): baseline ignores the relation/hierarchy and grabs the wrong object or wrong order; RSG-Grasp does it right. Record turntables for README/slides.

---

## 4. Tools & datasets (all standard, all convenient)

| Purpose | Use |
|---|---|
| Scene-graph backbone | **ConceptGraphs** (open-vocab, zero-train) |
| 6-DoF grasp | **AnyGrasp** (SDK) or **Contact-GraspNet** (fully open) |
| Referring-grasp eval | **OCID-VLG / OCID-Ref** (cluttered tabletop, real RGB-D) |
| Grasp-quality eval | **GraspNet-1Billion** |
| Closed-loop sim | **LIBERO** (MuJoCo) or **Isaac Lab** |
| Demo / viz | **Open3D**, **rerun.io**, **Gradio** (+ Whisper for speech) |

No simulator needed for Phases 1–2 (static RGB-D). Sim only for the closed-loop demo.

---

## 5. Evaluation

- **Per-subtask referring accuracy** — overall + **relational subset** (on/inside/left/near), on OCID-VLG. *(Same easy metric as the flat version — keeps it de-risked.)*
- **Grasp success / AP** — GraspNet-1Billion + grasp-on-correct-object rate.
- **Task completion rate** — full high-level task in sim (LIBERO/Isaac Lab).

**Ablation (the proof):**

| Config | Subtask acc | Relational-subset acc | Task completion |
|---|---|---|---|
| flat referring grasp (no hierarchy) | | | n/a |
| + LLM hierarchy, LLM-guessed relations | | | |
| + **geometry-verified relations** (ours) | | | |
| + **executability filtering** (ours) | | | |

Headline target: geometry-verified relations win the **relational subset**; the hierarchy lifts **task completion** over single-step baselines.

---

## 6. Phased plan (each phase ships something)

- **P0 — setup (½–1 day).** ConceptGraphs on OCID/Replica; AnyGrasp wrapper; Open3D viewer skeleton.
- **P1 — grasp core + first demo (2–3 days).** single instruction → ground → grasp → 3D viz, on OCID-VLG. **Deliverable: working referring-grasp number + basic demo.**
- **P2 — the contribution (3–4 days).** `relations.py` (geometry-verified) + executability filter; run ablation; left-vs-right demo. **Deliverable: research result + money-shot demo.**
- **P3 — hierarchy layer (2–3 days).** thin LLM decomposition (cap 2–3 subtasks) → loop the core per subtask; graph updates between steps. **Deliverable: hierarchical demo + task-completion number.**
- **P4 — closed loop + write-up (3–5 days).** port to LIBERO/Isaac Lab, arm executes; failure analysis; README with turntables + ablation.

---

## 7. Why it's sure to hit the goal

- Grasp core = proven off-the-shelf parts → P1 produces a working system + demo.
- Hierarchy (P3) and relations (P2) are **additive** — if a piece underperforms, you still have a benchmarked, demo-able project.
- **Cap subtasks at 2–3** to bound long-horizon compounding failure (the main risk in hierarchy).
- Every phase is independently showable and resume-worthy.

---

## 8. Caveats

- Crowded area (referring grasping has many 2024–26 papers) → as a *paper*, carve novelty to the **executable + geometry-verified-relational hierarchy**, eval on the relational subset; as an *internship project with a great demo + real numbers*, it's strong regardless.
- ConceptGraphs is heavy/offline → use a lightweight single/few-view subset for tabletop, or **Clio** for online.
- Scope discipline: get the P2 ablation number before P3; don't let the hierarchy block the grasp core.
- AnyGrasp has an SDK license — Contact-GraspNet is the fully-open fallback.

---

## 9. Repo skeleton

```
rsg-grasp/
├── perception/
│   ├── conceptgraphs_wrapper.py   # [stub] RGB-D → object nodes (label, points, centroid)
│   └── relations.py               # geometry-verified on/inside/left/near edges
├── grounding/
│   ├── parse.py                   # instruction → noun phrase + relation constraints
│   └── resolve.py                 # relational reference resolution
├── hierarchy/
│   └── decompose.py               # high-level task → 2–3 ordered subtasks (LLM)
├── grasp/
│   └── anygrasp_wrapper.py        # [stub] target points → 6-DoF grasp
├── sim/
│   └── execute.py                 # closed-loop per subtask (LIBERO/Isaac Lab)
├── demo/
│   ├── app.py                     # Gradio UI
│   └── viz.py                     # Open3D/rerun scene-graph + grasp render
├── eval/
│   ├── referring_acc.py           # overall + relational subset
│   ├── task_completion.py
│   └── run_ablation.py
└── configs/default.yaml
```

Fill the two `[stub]` wrappers (ConceptGraphs, AnyGrasp); the rest — relations, grounding, hierarchy, demo, eval — is yours, and is where the contribution lives.
