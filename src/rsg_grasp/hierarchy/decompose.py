"""LLM task decomposition: high-level instruction -> ordered referring subtasks.

"clear the three cups off the desk"
    -> ["grasp the red cup", "grasp the blue cup", "grasp the green cup"]

Design rule (see Scene_Graph_Grasping_Plan.md): this is a *thin additive layer*.
It is capped at `max_subtasks` (default 3) to bound long-horizon compounding
failure, and it degrades gracefully — if no API key is configured or the LLM is
disabled, the instruction is returned as a single subtask so the grasp core still runs.

Uses the Anthropic Messages API. Default model `claude-sonnet-4-6`: decomposition
is a simple structured task, so Sonnet is the cost/quality sweet spot; override via
configs/default.yaml -> hierarchy.llm.model (claude-opus-4-8 for the strongest).
"""

from __future__ import annotations

import json
import os
import re

from rsg_grasp.types import Subtask

_SYSTEM = (
    "You decompose a household robot instruction into an ordered list of atomic "
    "GRASP subtasks. Each subtask must be a single referring expression naming ONE "
    "object to grasp, optionally with a spatial relation (on/inside/left/right/near). "
    "Return STRICT JSON: {\"subtasks\": [\"...\", \"...\"]}. No prose."
)


def _fallback(instruction: str) -> list[Subtask]:
    """No-LLM path: treat the whole instruction as one subtask."""
    return [Subtask(index=0, instruction=instruction.strip())]


def _extract_json(text: str) -> dict:
    """Tolerant JSON extraction (handles models that wrap JSON in prose/fences)."""
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError(f"no JSON object in model output: {text!r}")
    return json.loads(m.group(0))


def decompose(instruction: str, cfg: dict | None = None) -> list[Subtask]:
    """Split a high-level instruction into <= max_subtasks ordered Subtasks.

    Args:
        instruction: the high-level natural-language task.
        cfg: the `hierarchy` config block. Relevant keys:
            enabled (bool), max_subtasks (int), llm.{provider,model,temperature}.

    Returns:
        Ordered list of Subtasks. Falls back to a single subtask if the hierarchy
        is disabled, no API key is present, or the API call fails.
    """
    cfg = cfg or {}
    max_subtasks = int(cfg.get("max_subtasks", 3))

    if not cfg.get("enabled", False):
        return _fallback(instruction)

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        # Graceful degradation — the grasp core must never be blocked by the LLM.
        return _fallback(instruction)

    llm = cfg.get("llm", {})
    model = llm.get("model", "claude-sonnet-4-6")
    temperature = float(llm.get("temperature", 0.0))

    try:
        import anthropic  # imported lazily so the package imports without the SDK

        client = anthropic.Anthropic(api_key=api_key)
        msg = client.messages.create(
            model=model,
            max_tokens=512,
            temperature=temperature,
            system=_SYSTEM,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Instruction: {instruction}\n"
                        f"Return at most {max_subtasks} subtasks."
                    ),
                }
            ],
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", None) == "text")
        data = _extract_json(text)
        items = [s.strip() for s in data.get("subtasks", []) if s.strip()][:max_subtasks]
        if not items:
            return _fallback(instruction)
        return [Subtask(index=i, instruction=s) for i, s in enumerate(items)]
    except Exception:
        # Any failure (network, parse, SDK missing) degrades to single-subtask.
        return _fallback(instruction)
