"""Offline test harness: run an agent over the stand-in games, report scores.

Usage: python3 harness.py [--minutes 1] [--episodes 3] [--agent agent.py]
Scores are stand-in progress in [0,1]; mean mirrors the comp metric shape
(unweighted mean over games) but is NOT a leaderboard estimate.
Also reports decision latency vs the 200 ms grid / 90 s hard limit.
"""
import argparse
import importlib.util
import statistics
import sys
import time

from gga_local.protocol import Observation, default_tools
from gga_local.standins import GAMES, make_game


def load_agent(path):
    spec = importlib.util.spec_from_file_location("candidate_agent", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, ".")
    spec.loader.exec_module(mod)
    return mod.Agent()


def run_episode(agent, game_id, minutes, seed):
    game = make_game(game_id, minutes=minutes)
    raw = game.reset(seed)
    tools = default_tools()
    latencies = []
    done = False
    while not done:
        obs = Observation(image=raw["image"], info=raw["info"],
                          last_action=raw["last_action"],
                          elapsed_s=raw["elapsed_s"])
        t0 = time.perf_counter()
        action = agent.step(obs, tools)
        latencies.append((time.perf_counter() - t0) * 1000)
        raw, done = game.step(action)
    return game.score(), latencies


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=1.0)
    ap.add_argument("--episodes", type=int, default=3)
    ap.add_argument("--agent", default="agent.py")
    args = ap.parse_args()

    agent = load_agent(args.agent)  # one instance, all games (comp rule)
    print(f"agent={args.agent} minutes/game={args.minutes} "
          f"episodes={args.episodes} (STAND-IN games, not leaderboard)")
    means, all_lat = [], []
    for game_id in GAMES:
        scores = []
        for ep in range(args.episodes):
            s, lat = run_episode(agent, game_id, args.minutes, seed=ep)
            scores.append(s)
            all_lat += lat
        means.append(statistics.mean(scores))
        print(f"  {game_id:22s} scores={scores} mean={means[-1]:.4f}")
    print(f"MEAN over {len(GAMES)} games: {statistics.mean(means):.4f}")
    print(f"decision latency ms: median={statistics.median(all_lat):.3f} "
          f"max={max(all_lat):.3f} (grid 200 ms, hard limit 90 s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
