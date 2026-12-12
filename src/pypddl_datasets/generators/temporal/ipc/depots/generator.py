#!/usr/bin/env python3
# Wrapper of classical/ipc/depots (typed STRIPS task, port of pddl-generators
# depots/depots.cc, the IPC 2002 generator) plus the total-time metric (`simple_time`)
# and, for `time`, the fluents depots.cc still draws but no longer prints: truck speeds,
# hoist powers, crate weights and asymmetric distances between places.

from __future__ import annotations

import argparse
import random
import sys

from pypddl_datasets.generators.classical.ipc.depots.generator import make_problem as make_strips_problem

VARIANTS = ("time", "simple_time")


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_depots: int,
    num_distributors: int,
    num_trucks: int,
    num_pallets: int,
    num_hoists: int,
    num_crates: int,
    seed: int | None = None,
    variant: str = "time",
    max_weight: int = 100,
) -> str:
    """Generate a temporal Depots task.

    Objects, initial stacks and goal towers follow the IPC STRIPS generator
    (classical/ipc/depots); pallets and hoists are raised to one per place. ``time``
    adds, as upstream ``depots.cc``: truck speed and hoist power uniform in 1..10,
    crate weight uniform in ``1..max_weight`` (100 for the IPC automatic tasks, 1 for
    the hand-coded ones) and a distance uniform in 1..10 for each ordered pair of
    distinct places (0 to itself). Both variants minimise total-time.
    """
    for name, value in (
        ("num_depots", num_depots),
        ("num_distributors", num_distributors),
        ("num_trucks", num_trucks),
        ("num_pallets", num_pallets),
        ("num_hoists", num_hoists),
        ("num_crates", num_crates),
        ("max_weight", max_weight),
    ):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")

    rng = random.Random(seed)
    strips = make_strips_problem(
        num_depots, num_distributors, num_trucks, num_pallets, num_hoists, num_crates,
        seed=rng.getrandbits(32), typed=True,
    )
    strips = strips.replace("(:domain depots)", "(:domain depot)", 1)
    head, goal = strips.split("\n)\n\n(:goal", 1)
    if variant == "time":
        places = [f"depot{i}" for i in range(num_depots)] + [f"distributor{i}" for i in range(num_distributors)]
        fluents = [f"\t(= (speed truck{i}) {rng.randint(1, 10)})" for i in range(num_trucks)]
        fluents += [f"\t(= (power hoist{i}) {rng.randint(1, 10)})" for i in range(max(num_hoists, len(places)))]
        fluents += [f"\t(= (weight crate{i}) {rng.randint(1, max_weight)})" for i in range(num_crates)]
        fluents += [f"\t(= (distance {a} {b}) {0 if a == b else rng.randint(1, 10)})" for a in places for b in places]
        head += "\n" + "\n".join(fluents)
    return head + "\n)\n\n(:goal" + goal[:-2] + "\n(:metric minimize (total-time)))\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Depots PDDL problem.")
    parser.add_argument("-e", "--num-depots", type=int, required=True)
    parser.add_argument("-i", "--num-distributors", type=int, required=True)
    parser.add_argument("-t", "--num-trucks", type=int, required=True)
    parser.add_argument("-p", "--num-pallets", type=int, required=True)
    parser.add_argument("-u", "--num-hoists", type=int, required=True, help="number of hoists (upstream -h)")
    parser.add_argument("-c", "--num-crates", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="time")
    parser.add_argument("-w", "--max-weight", type=int, default=100, help="crate weight bound (default: 100)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
