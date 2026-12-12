#!/usr/bin/env python3
# Reconstruction of the IPC 2008 model-train tasks (no generator was published),
# after the layouts of IBM-Labs/generalized-temporal-planning-benchmark
# model-train/generator.py (MIT): `loop` (IPC p01-p14) and `crossover` (p15-p30).
# Unlike that generator, goals are drawn without a witness plan, like the IPC
# tasks, which no planner is known to solve.

from __future__ import annotations

import argparse
import random
import sys

LAYOUTS = ("loop", "crossover")

# switch -> (entrances, exits, initial entrance, initial exit)
Switches = dict[str, tuple[list[str], list[str], str, str]]


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _loop_layout(n: int) -> tuple[dict[str, int], Switches]:
    """Tracks hor1..n between a left connector chain going down and a right one going up; seg-goal is a
    siding from sw-left1 to sw-left<n>. Upper tracks leave the right chain, lower ones the left chain."""
    hor, left, right = ([f"seg-{name}{k}" for k in range(n + 1)] for name in ("hor", "left", "right"))
    segments = {hor[k]: 100 for k in range(1, n + 1)} | {"seg-goal": 41 + 21 * (n - 1)}
    segments |= {names[k]: 20 for k in range(1, n) for names in (left, right)}
    switches: Switches = {}
    for k in range(1, n + 1):
        if k == 1:
            switches["sw-left1"] = ([hor[1]], ["seg-goal", left[1]], hor[1], left[1])
            switches["sw-right1"] = ([right[1]], [hor[1]], right[1], hor[1])
        elif k == n:
            switches[f"sw-left{k}"] = (["seg-goal", left[k - 1]], [hor[k]], left[k - 1], hor[k])
            switches[f"sw-right{k}"] = ([hor[k]], [right[k - 1]], hor[k], right[k - 1])
        elif k <= n // 2:
            switches[f"sw-left{k}"] = ([hor[k], left[k - 1]], [left[k]], left[k - 1], left[k])
            switches[f"sw-right{k}"] = ([right[k]], [hor[k], right[k - 1]], right[k], right[k - 1])
        else:
            switches[f"sw-left{k}"] = ([left[k - 1]], [hor[k], left[k]], left[k - 1], left[k])
            switches[f"sw-right{k}"] = ([hor[k], right[k]], [right[k - 1]], right[k], right[k - 1])
    return segments, switches


def _crossover_layout(n: int) -> tuple[dict[str, int], Switches]:
    """Tracks split into halves hor<k>a/b by a crossover switch per track pair; every b-half joins the left
    chain down to seg-hor-back, the right chain goes up from it and feeds every a-half."""
    a, b = ([f"seg-hor{k}{half}" for k in range(n + 1)] for half in "ab")
    left, right = ([f"seg-{name}{k}" for k in range(n + 1)] for name in ("left", "right"))
    segments = {names[k]: 50 for k in range(1, n + 1) for names in (a, b)} | {"seg-hor-back": 123}
    segments |= {names[k]: 20 for k in range(1, n) for names in (left, right)}
    switches: Switches = {}
    for k in range(1, n + 1):
        down = left[k] if k < n else "seg-hor-back"
        up = right[k] if k < n else "seg-hor-back"
        if k == 1:
            switches["sw-left1"] = ([b[1]], [down], b[1], down)
            switches["sw-right1"] = ([up], [a[1]], up, a[1])
        else:
            switches[f"sw-left{k}"] = ([b[k], left[k - 1]], [down], left[k - 1], down)
            switches[f"sw-right{k}"] = ([up], [a[k], right[k - 1]], up, right[k - 1])
    for j in range(1, n, 2):
        switches[f"sw{j}{j + 1}"] = ([a[j], a[j + 1]], [b[j], b[j + 1]], a[j], b[j])
    return segments, switches


def _crossover_goals(rng: random.Random, n: int, trains: list[int]) -> dict[int, int]:
    """Pairwise different goal tracks, never the own one: the crossover partner with probability 0.6 if
    free, else with probability 1/2 a free track at distance <= 2, else any free track."""
    while True:
        free = set(range(1, n + 1))
        goals: dict[int, int] = {}
        for k in rng.sample(trains, len(trains)):
            partner = k + 1 if k % 2 else k - 1
            near = sorted(g for g in free - {k, partner} if abs(g - k) <= 2)
            others = sorted(free - {k})
            if not others:
                break
            if partner in free and rng.random() < 0.6:
                goals[k] = partner
            elif near and rng.random() < 0.5:
                goals[k] = rng.choice(near)
            else:
                goals[k] = rng.choice(others)
            free.discard(goals[k])
        else:
            return goals


def make_problem(num_tracks: int, num_trains: int, seed: int | None = None, layout: str = "loop") -> str:
    """Generate a temporal Model Train task.

    ``num_tracks`` (even) parallel tracks, trains on ``num_trains`` uniformly drawn
    ones, each with its head at the end of its track. ``loop``: train lengths
    10..100, every train must visit seg-goal and come back to its track.
    ``crossover``: lengths 6..50, every train must end (head and tail) in a random
    half of another track.
    """
    if not _is_int(num_tracks) or num_tracks < 2 or num_tracks % 2:
        raise ValueError("num_tracks must be an even integer at least 2")
    if not _is_int(num_trains) or not 1 <= num_trains <= num_tracks:
        raise ValueError("num_trains must be an integer in 1..num_tracks")
    if layout not in LAYOUTS:
        raise ValueError(f"layout must be one of {', '.join(LAYOUTS)}")

    rng = random.Random(seed)
    trains = sorted(rng.sample(range(1, num_tracks + 1), num_trains))
    if layout == "loop":
        segments, switches = _loop_layout(num_tracks)
        home = {k: f"seg-hor{k}" for k in trains}
        lengths = {k: rng.randint(10, 100) for k in trains}
        goal_segments = home
    else:
        segments, switches = _crossover_layout(num_tracks)
        home = {k: f"seg-hor{k}a" for k in trains}
        lengths = {k: rng.randint(6, 50) for k in trains}
        goal_tracks = _crossover_goals(rng, num_tracks, trains)
        goal_segments = {k: f"seg-hor{goal_tracks[k]}{rng.choice('ab')}" for k in trains}

    init = [f"(= (segment-length {s}) {length})" for s, length in segments.items()]
    facts: list[str] = []
    for k in trains:
        head = segments[home[k]]
        init += [f"(= (train-length train{k}) {lengths[k]})", f"(= (head-segment-position train{k}) {head})"]
        init.append(f"(= (tail-segment-position train{k}) {head - lengths[k]})")
        facts += [f"(head-segment train{k} {home[k]})", f"(tail-segment train{k} {home[k]})", f"(idle train{k})"]
        facts += [f"(first-train-in-head-segment train{k})", f"(last-train-in-tail-segment train{k})"]
    for switch, (entrances, exits, entrance, exit_) in switches.items():
        facts += [f"(switch-has-entrance {switch} {s})" for s in entrances]
        facts += [f"(switch-has-exit {switch} {s})" for s in exits]
        facts += [f"(switch-available {switch})", f"(switch-entrance {switch} {entrance})"]
        facts.append(f"(switch-exit {switch} {exit_})")
    facts += [f"(segment-empty {s})" for s in segments if s not in home.values()]
    init += sorted(facts)

    goals = [f"(head-segment train{k} {goal_segments[k]})" for k in trains]
    goals += [f"(tail-segment train{k} {goal_segments[k]})" for k in trains]
    if layout == "loop":
        goals += [f"(visited-segment train{k} seg-goal)" for k in trains]

    objects = [f"{s} - segment" for s in sorted(segments)] + [f"{s} - switch" for s in sorted(switches)]
    objects += [f"train{k} - train" for k in trains]
    nl = "\n    "
    return f"""(define (problem model-train-time-metric-{layout}-{num_tracks}-{num_trains})
  (:domain model-train-time-metric)
  (:objects
    {nl.join(objects)}
  )
  (:init
    {nl.join(init)}
  )
  (:goal (and
    {nl.join(goals)}
  ))
  (:metric minimize (total-time))
)
""".lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Model Train PDDL problem.")
    parser.add_argument("-n", "--num-tracks", type=int, required=True, help="parallel tracks (even)")
    parser.add_argument("-t", "--num-trains", type=int, required=True)
    parser.add_argument("-l", "--layout", choices=LAYOUTS, default="loop")
    parser.add_argument("-s", "--seed", type=int)
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
