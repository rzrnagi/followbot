"""Per-subtask referring accuracy — overall + relational subset (OCID-VLG).

The headline P1-P2 metric: given (instruction, scene graph, gold target id), does
grounding resolve to the correct node? We report overall accuracy and, separately,
accuracy on the *relational subset* (instructions containing on/inside/left/near),
where geometry-verified relations are expected to beat label-only / LLM-guessed baselines.

The OCID-VLG loader is a stub (P1). `evaluate()` works now on any iterable of
in-memory examples, so it is unit-testable and reusable for the ablation.
"""

from __future__ import annotations

from dataclasses import dataclass

from dataclasses import replace

from rsg_grasp.grounding.parse import parse_instruction
from rsg_grasp.grounding.resolve import resolve
from rsg_grasp.types import SceneGraph


@dataclass
class ReferExample:
    instruction: str
    graph: SceneGraph
    gold_target_id: int


@dataclass
class ReferReport:
    n: int
    n_relational: int
    overall_acc: float
    relational_acc: float

    def as_row(self) -> dict:
        return {
            "n": self.n,
            "overall_acc": round(self.overall_acc, 4),
            "relational_acc": round(self.relational_acc, 4),
        }


def _is_relational(instruction: str) -> bool:
    q = parse_instruction(instruction)
    return len(q.constraints) > 0


def evaluate(examples, use_relations: bool = True) -> ReferReport:
    """Compute overall + relational-subset referring accuracy over `examples`.

    Args:
        use_relations: if True (ours), relation constraints both filter and rank
            candidates. If False (label-only baseline), constraints are *dropped*
            entirely before resolution — so relational queries with multiple
            same-label objects degrade to a label-only guess, which is exactly the
            failure mode the ablation is meant to expose.
    """
    n = n_rel = correct = correct_rel = 0
    for ex in examples:
        n += 1
        relational = _is_relational(ex.instruction)
        n_rel += int(relational)
        try:
            query = parse_instruction(ex.instruction)
            if not use_relations:
                query = replace(query, constraints=[])  # strip relation constraints
            pred = resolve(query, ex.graph, relation_required=use_relations)
            hit = int(pred.id == ex.gold_target_id)
        except Exception:
            hit = 0
        correct += hit
        if relational:
            correct_rel += hit
    return ReferReport(
        n=n,
        n_relational=n_rel,
        overall_acc=correct / n if n else 0.0,
        relational_acc=correct_rel / n_rel if n_rel else 0.0,
    )
