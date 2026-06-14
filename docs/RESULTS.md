# Results

Numbers are added as each phase lands. Until P1 wires the real backends + datasets,
the only figures here come from the **synthetic toy set** and demonstrate the harness
and the expected ordering, not publishable accuracy.

## Headline ablation (target)

| Config | Subtask acc | Relational-subset acc | Task completion |
|---|---|---|---|
| flat referring grasp (no hierarchy) | _tbd_ | _tbd_ | n/a |
| + LLM hierarchy, LLM-guessed relations | _tbd_ | _tbd_ | _tbd_ |
| + **geometry-verified relations** (ours) | _tbd_ | _tbd_ | _tbd_ |
| + **executability filtering** (ours) | _tbd_ | _tbd_ | _tbd_ |

**Hypothesis:** geometry-verified relations win the relational subset; the hierarchy
lifts task completion over single-step baselines.

## Synthetic harness check (P0)

Produced by `make ablation` (`python -m rsg_grasp.eval.run_ablation`) on the toy
scene — sanity-checks that label-only grounding fails relational queries while
geometry-verified grounding solves them. **Not a real benchmark.**

> _Paste the latest `make ablation` output here._

## Real benchmarks (to be filled)

- **Referring accuracy (OCID-VLG)** — overall + relational subset. _P1–P2._
- **Grasp AP (GraspNet-1Billion)** + grasp-on-correct-object rate. _P1–P2._
- **Task completion (LIBERO-Spatial / -Long)** — full high-level task in sim. _P3–P4._

## Figures

- Money-shot left-vs-right contrast (baseline grabs wrong object/order; ours correct).
- Turntable renders for README/slides. _(stored under `docs/assets/`, git-tracked GIFs.)_
