"""Local mirror of the GGA competition protocol (gga/protocol.py).

Grounded in public competition materials (Dec 2026):
- Observation: image (JPEG bytes), frames, history, info{description, controls,
  remaining_s, width, height, game_id/title/genre for sample games only},
  last_action, elapsed_s.
- Action(tool, params) with 11 tools; tools list carries JSON schemas.
- Game runs 20 fps, decision point every 4 frames (200 ms); it never waits.
- One Agent instance plays all 32 games back to back; elapsed_s dropping
  near 0 signals a new game -> reset per-game state.
Exact field defaults below are local conveniences, not official guarantees.
"""
from dataclasses import dataclass, field

NAMED_KEYS = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Space",
              "Enter", "Escape", "Shift", "Control", "Alt", "Tab",
              "Backspace", "Delete", "Home", "End", "PageUp", "PageDown"]

TOOLS = ["click", "move", "drag", "scroll", "press_key", "hold_keys",
         "key_down", "key_up", "wait", "sequence", "skip"]


@dataclass
class ToolSpec:
    name: str
    schema: dict = field(default_factory=dict)


@dataclass
class Action:
    tool: str
    params: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.tool not in TOOLS:
            raise ValueError(f"unknown tool {self.tool!r}; expected one of {TOOLS}")


@dataclass
class Observation:
    image: bytes = b""                 # JPEG frame; pixels = action coords
    frames: list = field(default_factory=list)    # frames since last decision
    history: list = field(default_factory=list)   # up to 8 earlier frames
    info: dict = field(default_factory=dict)      # brief + remaining_s/w/h
    last_action: dict = field(default_factory=dict)  # incl. refusal reason
    elapsed_s: float = 0.0


def default_tools(width=960, height=540):
    xy = {"type": "object", "properties": {
        "x": {"type": "number", "minimum": 0, "maximum": width},
        "y": {"type": "number", "minimum": 0, "maximum": height}}}
    key = {"type": "object", "properties": {"key": {"type": "string"}}}
    schemas = {
        "click": xy, "move": xy, "scroll": xy,
        "drag": {"type": "object", "properties": {
            "x": {}, "y": {}, "x2": {}, "y2": {}, "duration_ms": {}}},
        "press_key": key, "key_down": key, "key_up": key,
        "hold_keys": {"type": "object", "properties": {
            "keys": {"type": "array"}, "duration_ms": {"type": "number"}}},
        "wait": {"type": "object", "properties": {"duration_ms": {}}},
        "sequence": {"type": "object", "properties": {
            "steps": {"type": "array", "maxItems": 200}}},
        "skip": {"type": "object", "properties": {}},
    }
    return [ToolSpec(name=t, schema=schemas[t]) for t in TOOLS]
