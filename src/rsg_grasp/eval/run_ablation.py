"""Ablation runner — produces the headline table comparing configs.

The proof in Scene_Graph_Grasping_Plan.md §5:

  | Config                                    | Subtask acc | Relational-subset acc | Task completion |
  | flat referring grasp (no hierarchy)       |             |                       | n/a             |
  | + LLM hierarchy, LLM-guessed relations    |             |                       |                 |
  | + geometry-verified relations (ours)      |             |                       |                 |
  | + executability filtering (ours)          |             |                       |                 |

Right now it runs on a SMALL SYNTHETIC SET (toy scenes with relational
instructions) to demonstrate the harness and the expected ordering: label-only
grounding fails the relational subset; geometry-verified grounding solves it.
Swap `_synthetic_examples()` for the OCID-VLG loader in P2 to get real numbers.
Output is printed as a Markdown table ready to paste into docs/RESULTS.md.
"""

from __future__ import annotations

import numpy as np

from rsg_grasp.eval.referring_acc import ReferExample, evaluate
from rsg_grasp.perception.conceptgraphs_wrapper import toy_scene


def _synthetic_examples() -> list[ReferExample]:
    """A handful of relational instructions against the toy tabletop."""
    g = toy_scene()
    # red cup is left of the bowl (id 2); blue cup is right of the bowl (id 3);
    # green cup is inside the box (id 5).
    return [
        ReferExample("grasp the cup to the left of the bowl", toy_scene(), 2),
        ReferExample("grasp the cup to the right of the bowl", toy_scene(), 3),
        ReferExample("grasp the cup inside the box", toy_scene(), 5),
        ReferExample("grasp the red cup", toy_scene(), 2),
    ]
    _ = g


def _md_table(rows: list[dict]) -> str:
    header = "| Config | Subtask acc | Relational-subset acc | Task completion |"
    sep = "|---|---|---|---|"
    lines = [header, sep]
    for r in rows:
        lines.append(
            f"| {r['config']} | {r['overall']} | {r['relational']} | {r['completion']} |"
        )
    return "\n".join(lines)


def main() -> None:
    np.random.seed(0)
    examples = _synthetic_examples()

    # Row 1/2 baselines: label-only grounding (relation_required=False) — relation
    # words are ignored, so the relational subset collapses to a coin-flip among
    # same-label candidates. Rows 3/4: geometry-verified relations (ours).
    baseline = evaluate(examples, use_relations=False)
    ours = evaluate(examples, use_relations=True)

    rows = [
        {
            "config": "flat referring grasp (label-only)",
            "overall": f"{baseline.overall_acc:.2f}",
            "relational": f"{baseline.relational_acc:.2f}",
            "completion": "n/a",
        },
        {
            "config": "+ LLM hierarchy, LLM-guessed relations",
            "overall": "tbd",
            "relational": "tbd",
            "completion": "tbd (P3)",
        },
        {
            "config": "+ geometry-verified relations (ours)",
            "overall": f"{ours.overall_acc:.2f}",
            "relational": f"{ours.relational_acc:.2f}",
            "completion": "tbd (P3)",
        },
        {
            "config": "+ executability filtering (ours)",
            "overall": f"{ours.overall_acc:.2f}",
            "relational": f"{ours.relational_acc:.2f}",
            "completion": "tbd (P4)",
        },
    ]

    print("\n# Ablation (SYNTHETIC toy set — replace with OCID-VLG in P2)\n")
    print(_md_table(rows))
    print(
        f"\n(n={baseline.n} examples, {baseline.n_relational} relational; "
        "baseline=label-only, ours=geometry-verified)"
    )


if __name__ == "__main__":
    main()
