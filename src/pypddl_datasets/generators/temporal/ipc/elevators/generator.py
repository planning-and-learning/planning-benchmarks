#!/usr/bin/env python3
# Wrapper of classical/ipc/elevators for the IPC 2008 temporal tasks
# (pddl-generators elevators/generate_pddl.c with temporal=1, and numeric=1 for
# the numeric-fluents set): the same building, elevators and passengers, travel
# times instead of costs, minimising total-time.

from __future__ import annotations

import argparse
import math
import re
import sys

from pypddl_datasets.generators.classical.ipc.elevators.generator import make_problem as make_classical_problem

VARIANTS = ("strips", "numeric")
DOORS_DELAY = 4
SLOW_SPEED = 8  # time per floor
FAST_ACCELERATION = 0.2


def _fast_time(match: re.Match[str]) -> str:
    time = DOORS_DELAY + math.ceil(2 * math.sqrt((int(match[2]) - int(match[1])) / FAST_ACCELERATION))
    return f"(= (travel-fast n{match[1]} n{match[2]}) {time})"


def make_problem(
    num_areas: int,
    area_size: int,
    num_passengers: int,
    num_fast_elevators: int = 2,
    num_slow_elevators: int = 1,
    seed: int | None = None,
    variant: str = "strips",
    fast_capacity: int = 3,
    slow_capacity: int = 2,
) -> str:
    """Generate a temporal Elevators task with ``num_areas * area_size + 1`` floors.

    The sizes are validated by classical/ipc/elevators.
    Building, elevators and passengers as in classical/ipc/elevators. A slow
    elevator needs ``4 + 8 * d`` time for ``d`` floors, a fast one
    ``4 + ceil(2 * sqrt(d / 0.2))``. ``variant="numeric"`` writes floors ``f*`` and
    numeric ``passengers``/``capacity`` instead of count objects.
    """
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    problem = make_classical_problem(
        num_areas,
        area_size,
        num_passengers,
        num_fast_elevators,
        num_slow_elevators,
        fast_cost=0,
        stop_fast_cost=0,
        fast_capacity=fast_capacity,
        slow_cost=SLOW_SPEED,
        stop_slow_cost=DOORS_DELAY,
        slow_capacity=slow_capacity,
        seed=seed,
    )
    problem = re.sub(r"\(= \(travel-fast n(\d+) n(\d+)\) \d+\)", _fast_time, problem)
    problem = problem.replace("    (= (total-cost) 0)\n", "").replace("(total-cost)", "(total-time)")
    num_floors = num_areas * area_size + 1
    name = f"elevators-time-p{num_floors - 1}_{num_passengers}"
    problem = re.sub(r"\(problem \S+\)", f"(problem {name})", problem)
    if variant == "strips":
        return problem.replace("(:domain elevators-sequencedstrips)", "(:domain elevators-time)")

    # numeric: drop the count objects and facts, floors become f*, capacities numbers.
    capacities: dict[str, int] = {}
    for lift in re.findall(r"\(can-hold (\S+) n\d+\)", problem):
        capacities[lift] = capacities.get(lift, 0) + 1
    problem = re.sub(r"    \((next|can-hold) .*\n", "", problem)
    problem = re.sub(
        r"\(passengers (\S+) n0\)",
        lambda m: f"(= (passengers {m[1]}) 0)\n    (= (capacity {m[1]}) {capacities[m[1]]})",
        problem,
    )
    floors = " ".join(f"n{i}" for i in range(num_floors))
    problem = re.sub(r"(?m)^    .* - count$", f"    {floors} - floor", problem)
    problem = re.sub(r"\bn(\d+)\b", r"f\1", problem)
    return problem.replace("(:domain elevators-sequencedstrips)", "(:domain elevators-time-numeric)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Elevators PDDL problem.")
    parser.add_argument("num_areas", type=int)
    parser.add_argument("area_size", type=int)
    parser.add_argument("num_passengers", type=int)
    parser.add_argument("--num-fast-elevators", type=int, default=2)
    parser.add_argument("--num-slow-elevators", type=int, default=1, help="per area (default: 1)")
    parser.add_argument("--fast-capacity", type=int, default=3)
    parser.add_argument("--slow-capacity", type=int, default=2)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="strips")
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
