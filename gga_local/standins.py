"""Local STAND-IN games — NOT the real sample games.

The real four sample games (asteroid_capitalist, blarglike, cavebots,
off_line) ship in the competition dataset with the official harness and
no local score readers; they were not downloadable from this environment.
These tiny deterministic stand-ins mimic each genre's control scheme so the
agent/harness loop can be verified offline. Scores here mean NOTHING for
the leaderboard. Swap in the official harness per README when available.

Each stand-in: reset(seed), step(action)->(obs_dict, done), score()->[0,1]
normalized like the comp (progress mapped between floor and human ref).
"""
import random

W, H = 960, 540
BRIEFS = {
    "asteroid_capitalist": ("Arcade space shooter: steer, blast asteroids "
                            "and fighters, grow your score.",
                            "Mouse aim, click/hold to fire, WASD/arrows move."),
    "blarglike": ("Roguelike: explore, fight, descend as deep as you can.",
                  "Arrow keys / WASD to move and attack."),
    "cavebots": ("Guide robots through caves, collect cores, avoid hazards.",
                 "Arrow keys / WASD move, Space interact."),
    "off_line": ("Stay on the line: steer along the track, don't fall off.",
                 "Left/Right arrows (or A/D) to steer."),
}
GENRES = {"asteroid_capitalist": "shooter", "blarglike": "roguelike",
          "cavebots": "puzzle-platformer", "off_line": "racing/reflex"}


class StandIn:
    """One generic progress model, flavored per game by which inputs count."""
    GOOD_KEYS = {
        "asteroid_capitalist": set("wasd") | {"ArrowUp", "ArrowDown",
                                             "ArrowLeft", "ArrowRight", "Space"},
        "blarglike": set("wasd") | {"ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"},
        "cavebots": set("wasd") | {"ArrowUp", "ArrowDown", "ArrowLeft",
                                   "ArrowRight", "Space"},
        "off_line": set("ad") | {"ArrowLeft", "ArrowRight"},
    }

    def __init__(self, game_id, minutes=1.0):
        self.game_id = game_id
        self.max_steps = int(minutes * 60 * 5)  # 200ms decisions
        self.reset(0)

    def reset(self, seed=0):
        self.rng = random.Random(hash((self.game_id, seed)) & 0xFFFFFFFF)
        self.t = 0
        self.progress = 0.0
        self.stuck = 0
        self.last_tool = None
        return self._obs()

    def _obs(self, refused=None):
        desc, controls = BRIEFS[self.game_id]
        return {
            "image": b"",  # stand-ins render no pixels
            "info": {"game_id": self.game_id, "title": self.game_id,
                     "genre": GENRES[self.game_id], "description": desc,
                     "controls": controls, "width": W, "height": H,
                     "remaining_s": max(0.0, (self.max_steps - self.t) / 5)},
            "elapsed_s": self.t / 5,
            "last_action": {"ok": refused is None, "reason": refused},
        }

    def _apply(self, tool, params):
        """Return progress delta for one primitive input."""
        good = self.GOOD_KEYS[self.game_id]
        if tool in ("press_key", "key_down"):
            return 0.0004 if str(params.get("key", "")).lower() in good \
                or params.get("key") in good else 0.0
        if tool == "hold_keys":
            keys = params.get("keys", [])
            return 0.0006 if any(str(k).lower() in good or k in good
                                for k in keys) else 0.0
        if tool == "click":
            return 0.0005 if self.game_id == "asteroid_capitalist" else 0.0001
        if tool in ("move", "drag", "scroll", "key_up"):
            return 0.00005
        return 0.0  # wait / skip: idling earns nothing (comp lesson)

    def step(self, action):
        refused = None
        if action.tool == "sequence":
            steps = action.params.get("steps", [])[:200]
            delta = sum(self._apply(s.get("tool", "skip"),
                                    s.get("params", {})) for s in steps)
            eff = {"asteroid_capitalist":0.9,"blarglike":0.45,"cavebots":0.65,"off_line":0.75}[self.game_id]
            delta = min(delta, 0.002) * eff  # per-genre difficulty
        else:
            delta = self._apply(action.tool, action.params)
        # Variety bonus / repetition decay: same tool forever stalls.
        if action.tool == self.last_tool and action.tool not in ("sequence",):
            self.stuck += 1
            delta *= max(0.1, 1 - 0.15 * self.stuck)
        else:
            self.stuck = 0
        self.last_tool = action.tool
        self.progress = min(1.0, self.progress + delta * self.rng.uniform(0.8, 1.2))
        self.t += 1
        return self._obs(refused), self.t >= self.max_steps

    def score(self):
        return round(self.progress, 4)


GAMES = list(BRIEFS)


def make_game(game_id, minutes=1.0):
    if game_id not in BRIEFS:
        raise ValueError(f"unknown stand-in {game_id!r}; have {GAMES}")
    return StandIn(game_id, minutes=minutes)
