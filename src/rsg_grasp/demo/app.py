"""Gradio demo: type an instruction, watch decompose -> ground -> grasp on a scene.

Runs on the built-in toy scene with zero weights/datasets, so it works straight
after `make setup`. Launch with `make demo` or `python -m rsg_grasp.demo.app`.

If Gradio isn't available, falls back to a one-shot CLI run so the pipeline is
always demonstrable.
"""

from __future__ import annotations

import argparse

import yaml

from rsg_grasp.demo.viz import scene_summary
from rsg_grasp.perception.conceptgraphs_wrapper import toy_scene
from rsg_grasp.pipeline import run_task

DEFAULT_CONFIG = "configs/default.yaml"
DEFAULT_INSTRUCTION = "grasp the red cup to the left of the bowl"


def _load_cfg(path: str) -> dict:
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        return {}


def _run(instruction: str, cfg: dict) -> str:
    """Run the pipeline on a fresh toy scene; return a text report.

    The toy scene ships no grasp weights, so we force the weight-free heuristic
    backend here regardless of `grasp.backend` in the config (which targets the
    real Contact-GraspNet for benchmarks).
    """
    cfg = {**cfg, "grasp": {**cfg.get("grasp", {}), "backend": "heuristic"}}
    graph = toy_scene(cfg.get("relations", {}))
    before = scene_summary(graph)
    results = run_task(instruction, graph, cfg)

    out = ["=== SCENE (before) ===", before, "", "=== SUBTASKS ==="]
    for r in results:
        if r.success and r.target is not None:
            g = r.grasp
            out.append(
                f"[{r.subtask.index}] {r.subtask.instruction!r} -> target '{r.target.label}' "
                f"(id {r.target.id}); grasp @ {g.position.round(3).tolist()} "
                f"width={g.width:.3f} score={g.score:.2f}"
            )
        else:
            out.append(f"[{r.subtask.index}] {r.subtask.instruction!r} -> FAILED: {r.error}")
    out += ["", "=== SCENE (after, grasped objects removed) ===", scene_summary(graph)]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="RSG-Grasp demo")
    ap.add_argument("--config", default=DEFAULT_CONFIG)
    ap.add_argument("--demo-scene", default="toy", choices=["toy"])
    ap.add_argument("--instruction", default=None, help="run once (CLI) instead of launching UI")
    args = ap.parse_args()
    cfg = _load_cfg(args.config)

    if args.instruction is not None:
        print(_run(args.instruction, cfg))
        return

    try:
        import gradio as gr
    except ImportError:
        print("(gradio not installed — running one-shot CLI demo)\n")
        print(_run(DEFAULT_INSTRUCTION, cfg))
        return

    with gr.Blocks(title="RSG-Grasp") as ui:
        gr.Markdown("# RSG-Grasp\nType a high-level instruction; watch decompose → ground → grasp.")
        inp = gr.Textbox(label="Instruction", value="clear the cups off the desk")
        btn = gr.Button("Run", variant="primary")
        out = gr.Textbox(label="Result", lines=24)
        btn.click(lambda s: _run(s, cfg), inputs=inp, outputs=out)
    ui.launch()


if __name__ == "__main__":
    main()
