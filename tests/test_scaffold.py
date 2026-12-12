import sys
sys.path.insert(0, ".")
from agent import Agent
from gga_local.protocol import Action, Observation, default_tools, TOOLS
from gga_local.standins import GAMES, make_game
from harness import run_episode


def test_tools_contract():
    assert [t.name for t in default_tools()] == TOOLS and len(TOOLS) == 11
    try:
        Action(tool="teleport")
        raise AssertionError("bad tool accepted")
    except ValueError:
        pass


def test_agent_never_idles_and_resets():
    a = Agent()
    act = a.step(Observation(info={"controls": "Arrow keys, Space"},
                             elapsed_s=0.0), default_tools())
    assert act.tool == "sequence" and 0 < len(act.params["steps"]) <= 200
    a.step(Observation(info={}, elapsed_s=50.0), default_tools())
    a.step(Observation(info={"controls": "mouse click"}, elapsed_s=0.0),
           default_tools())
    assert a.step_count == 1 and a.uses_mouse  # new game reset + reparse


def test_baseline_beats_idle():
    class Idle(Agent):
        def step(self, obs, tools):
            return Action(tool="skip")
    for g in GAMES:
        base, _ = run_episode(Agent(), g, minutes=1, seed=0)
        idle, _ = run_episode(Idle(), g, minutes=1, seed=0)
        assert idle == 0.0 and base > 0.2, (g, base, idle)


if __name__ == "__main__":
    test_tools_contract(); test_agent_never_idles_and_resets()
    test_baseline_beats_idle(); print("3/3 tests pass")
