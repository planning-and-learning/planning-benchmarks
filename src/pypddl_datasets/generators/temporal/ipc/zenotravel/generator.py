#!/usr/bin/env python3
# Port of pddl-generators zenotravel/zenogenerator.cc, the generator of the IPC 2002
# temporal tasks: `time` is its complex mode (`ztravel -c <seed> <cities> <planes>
# <people> 1000`, the mode the IPC "time" tasks were made with), `simple_time` is the
# STRIPS task of classical/ipc/zenotravel (typed, with a distance bound) plus the
# total-time metric, as `ztravel -s`.

from __future__ import annotations

import argparse
import random
import sys

from pypddl_datasets.generators.classical.ipc.zenotravel.generator import make_problem as make_strips_problem

VARIANTS = ("time", "simple_time")


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_cities: int,
    num_planes: int,
    num_people: int,
    seed: int | None = None,
    variant: str = "time",
    distance: int = 1000,
) -> str:
    """Generate a temporal Zenotravel task.

    Planes and people start at uniform cities; planes keep a uniform destination goal
    with probability 0.3, people with probability 0.97. ``time``: distances between
    distinct cities uniform in ``[distance/2, distance)``, slow burn 1..5, slow speed
    100..199, fuel below ``slow_burn * distance``, capacity ``(2.1 + u) * slow_burn *
    distance``, fast speed ``(1 + 2u) * slow_speed``, fast burn ``(2 + 2u) * slow_burn``,
    refuel rate ``2 * (1..slow_burn * distance)`` (u uniform in [0, 1)); boarding 0.3,
    debarking 0.6; metric ``w2 * total-time + w1/1000 * total-fuel-used`` with weights
    1..5. ``simple_time``: seven fuel levels, a plane's start level about uniform.
    """
    for name, value, minimum in (
        ("num_cities", num_cities, 1),
        ("num_planes", num_planes, 1),
        ("num_people", num_people, 1),
        ("distance", distance, 2),
    ):
        if not _is_int(value) or value < minimum:
            raise ValueError(f"{name} must be an integer at least {minimum}")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    if variant == "simple_time":
        strips = make_strips_problem(num_cities, num_planes, num_people, seed=seed, distance=distance, typed=True)
        return strips[:-2] + "\n(:metric minimize (total-time))\n)\n"

    rng = random.Random(seed)
    half = distance // 2
    path = [[0] * num_cities for _ in range(num_cities)]
    for i in range(num_cities):
        for j in range(i + 1, num_cities):
            path[i][j] = path[j][i] = rng.randrange(half) + half

    init: list[str] = []
    goals: list[str] = []
    for plane in range(1, num_planes + 1):
        location, destination = rng.randrange(num_cities), rng.randrange(num_cities)
        slow_burn = 1 + rng.randrange(5)
        slow_speed = 100 + rng.randrange(100)
        fuel = rng.randrange(slow_burn * distance)
        capacity = int((2.1 + rng.random()) * slow_burn * distance)
        fast_speed = int((1.0 + rng.random() * 2.0) * slow_speed)
        fast_burn = int((2.0 + rng.random() * 2.0) * slow_burn)
        refuel_rate = 2 * (1 + rng.randrange(slow_burn * distance))
        rng.randrange(10)  # zoom limit (numeric mode only)
        name = f"plane{plane}"
        init += [
            f"\t(at {name} city{location})",
            f"\t(= (slow-speed {name}) {slow_speed})",
            f"\t(= (fast-speed {name}) {fast_speed})",
            f"\t(= (capacity {name}) {capacity})",
            f"\t(= (fuel {name}) {fuel})",
            f"\t(= (slow-burn {name}) {slow_burn})",
            f"\t(= (fast-burn {name}) {fast_burn})",
            f"\t(= (refuel-rate {name}) {refuel_rate})",
        ]
        if rng.randrange(10) >= 7:
            goals.append(f"\t(at {name} city{destination})")
    for person in range(1, num_people + 1):
        location, destination = rng.randrange(num_cities), rng.randrange(num_cities)
        init.append(f"\t(at person{person} city{location})")
        if rng.randrange(100) >= 3:
            goals.append(f"\t(at person{person} city{destination})")
    init += [f"\t(= (distance city{i} city{j}) {path[i][j]})" for i in range(num_cities) for j in range(num_cities)]
    init += ["\t(= (total-fuel-used) 0)", "\t(= (boarding-time) 0.3)", "\t(= (debarking-time) 0.6)"]
    w1, w2 = 1 + rng.randrange(5), 1 + rng.randrange(5)

    objects = [f"\tplane{i} - aircraft" for i in range(1, num_planes + 1)]
    objects += [f"\tperson{i} - person" for i in range(1, num_people + 1)]
    objects += [f"\tcity{i} - city" for i in range(num_cities)]
    nl = "\n"
    return (f"""(define (problem ztravel-c{num_cities}-{num_planes}-{num_people})
(:domain zeno-travel)
(:objects
{nl.join(objects)}
\t)
(:init
{nl.join(init)}
)
(:goal (and
{nl.join(goals)}
\t))

(:metric minimize (+ (* {w2} (total-time)) (* {w1 / 1000:g} (total-fuel-used))))
)
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Zenotravel PDDL problem.")
    parser.add_argument("-c", "--num-cities", type=int, required=True)
    parser.add_argument("-a", "--num-planes", type=int, required=True)
    parser.add_argument("-p", "--num-people", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="time")
    parser.add_argument("-d", "--distance", type=int, default=1000, help="distance bound (default: 1000)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
