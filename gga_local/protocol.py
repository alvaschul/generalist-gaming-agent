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
    image: bytes = b""
    frames: list = field(default_factory=list)
    history: list = field(default_factory=list)
    info: dict = field(default_factory=dict)
    last_action: dict = field(default_factory=dict)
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
