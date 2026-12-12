"""Baseline GGA agent — submission-shaped, model-free.

Submission contract (official): notebook writes /kaggle/working/agent.py
defining `Agent` with step(obs, tools) -> Action, then serves it via
kaggle_evaluation.gga.gga_inference_server.GGAInferenceServer.
One instance plays all 32 games; reset state when elapsed_s drops to ~0.
Limits: 15 min startup, 90 s per decision (game ends past that).

This baseline is deliberately dumb-but-alive: it parses the brief's
controls, then issues `sequence` programs of varied inputs so the game
keeps receiving input while a future model thinks. Replace `plan()`
with a VLM/decision model; keep the guards (never idle, escape menus
with click/Enter, vary inputs to avoid stuck loops).
"""
import random
import re

try:  # official harness on Kaggle
    from gga.protocol import Action, Observation, ToolSpec  # noqa: F401
except ImportError:  # local scaffold
    from gga_local.protocol import Action, Observation, ToolSpec  # noqa: F401

KEY_HINTS = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Space",
             "Enter", "w", "a", "s", "d"]


class Agent:
    def __init__(self, seed=0):
        self.rng = random.Random(seed)
        self.reset_game()

    def reset_game(self):
        self.elapsed = -1.0
        self.step_count = 0
        self.keys = ["ArrowLeft", "ArrowRight", "Space", "Enter"]
        self.uses_mouse = True
        self.refusals = 0

    def _parse_brief(self, info):
        text = f"{info.get('description','')} {info.get('controls','')}"
        found = [k for k in KEY_HINTS
                 if re.search(rf"\b{re.escape(k)}\b", text, re.I)]
        if re.search(r"\bWASD\b", text, re.I):
            found += ["w", "a", "s", "d"]
        if re.search(r"left/right|steer", text, re.I):
            found += ["ArrowLeft", "ArrowRight"]
        self.keys = list(dict.fromkeys(found)) or self.keys
        self.uses_mouse = bool(re.search(r"mouse|click|aim", text, re.I))

    def plan(self, obs):
        """Return a timed input program (<=200 steps). Swap in a model here."""
        w = obs.info.get("width", 960)
        h = obs.info.get("height", 540)
        steps = []
        # Escape menus / start screens first, then sustained varied input.
        if self.step_count < 3:
            steps.append({"tool": "click",
                          "params": {"x": w // 2, "y": h // 2}})
            steps.append({"tool": "press_key", "params": {"key": "Enter"}})
        for _ in range(8):
            r = self.rng.random()
            if self.uses_mouse and r < 0.35:
                steps.append({"tool": "click", "params": {
                    "x": self.rng.randint(w // 4, 3 * w // 4),
                    "y": self.rng.randint(h // 4, 3 * h // 4)}})
            elif r < 0.8:
                steps.append({"tool": "hold_keys", "params": {
                    "keys": [self.rng.choice(self.keys)],
                    "duration_ms": self.rng.choice([120, 200, 300])}})
            else:
                steps.append({"tool": "press_key", "params": {
                    "key": self.rng.choice(self.keys)}})
        return steps

    def step(self, obs, tools):
        if obs.elapsed_s < self.elapsed:  # new game started
            self.reset_game()
            self._parse_brief(obs.info)
        self.elapsed = obs.elapsed_s
        if obs.last_action and obs.last_action.get("ok") is False:
            self.refusals += 1
        self.step_count += 1
        return Action(tool="sequence", params={"steps": self.plan(obs)})
