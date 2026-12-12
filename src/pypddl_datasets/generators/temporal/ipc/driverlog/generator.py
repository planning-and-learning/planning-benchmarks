#!/usr/bin/env python3
# Wrapper of classical/ipc/driverlog (typed STRIPS task, port of pddl-generators
# driverlog/generator.cc, the IPC 2002 generator) plus the total-time metric, as
# `dlog -s` (`simple_time`), and for `time` the walking and driving times of
# `dlog -t <seed> <junctions> <drivers> <packages> <trucks> 100`.

from __future__ import annotations

import argparse
import random
import re
import sys

from pypddl_datasets.generators.classical.ipc.driverlog.generator import make_problem as make_strips_problem

VARIANTS = ("time", "simple_time")


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_locations: int,
    num_drivers: int,
    num_packages: int,
    num_trucks: int,
    seed: int | None = None,
    variant: str = "time",
    distance: int = 100,
) -> str:
    """Generate a temporal Driverlog task.

    Road and foot-path graphs, start positions and goals follow the IPC STRIPS
    generator (classical/ipc/driverlog). ``time`` adds, as upstream: each half of a
    foot path (junction to path location) gets a walking time uniform in
    ``1..distance``, the same in both directions; each road a driving time uniform in
    ``1..distance``, the same in both directions. Both variants minimise total-time.
    """
    for name, value in (
        ("num_locations", num_locations),
        ("num_drivers", num_drivers),
        ("num_packages", num_packages),
        ("num_trucks", num_trucks),
        ("distance", distance),
    ):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")

    rng = random.Random(seed)
    strips = make_strips_problem(
        num_locations, num_drivers, num_packages, num_trucks, seed=rng.getrandbits(32), typed=True
    )
    head, goal = strips.split("\n)\n\t(:goal", 1)
    if variant == "time":
        fluents: list[str] = []
        for junction, middle in re.findall(r"\(path (s\d+) (p\d+-\d+)\)", head):
            d = rng.randint(1, distance)
            fluents += [
                f"\t(= (time-to-walk {junction} {middle}) {d})",
                f"\t(= (time-to-walk {middle} {junction}) {d})",
            ]
        for a, b in re.findall(r"\(link (s\d+) (s\d+)\)", head)[::2]:
            d = rng.randint(1, distance)
            fluents += [f"\t(= (time-to-drive {a} {b}) {d})", f"\t(= (time-to-drive {b} {a}) {d})"]
        head += "\n" + "\n".join(fluents)
    return head + "\n)\n\t(:goal" + goal[:-2] + "(:metric minimize (total-time))\n\n)\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Driverlog PDDL problem.")
    parser.add_argument("-l", "--num-locations", type=int, required=True, help="number of road junctions")
    parser.add_argument("-d", "--num-drivers", type=int, required=True)
    parser.add_argument("-p", "--num-packages", type=int, required=True)
    parser.add_argument("-t", "--num-trucks", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="time")
    parser.add_argument("--distance", type=int, default=100, help="time bound (default: 100)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
