#!/usr/bin/env python3
# Wrapper of classical/ipc/parking (port of pddl-generators
# parking/parking-generator.pl) for the IPC 2011/2014 temporal encoding: the same
# layouts, without action costs, minimising total-time.

from __future__ import annotations

import argparse
import sys

from pypddl_datasets.generators.classical.ipc.parking.generator import make_problem as make_classical_problem


def make_problem(num_curbs: int, num_cars: int, seed: int | None = None) -> str:
    """Generate a temporal Parking task (``num_cars`` at most ``2 * (num_curbs - 1)``).

    Cars start in shuffled order, between ``ceil(cars / 2)`` and ``min(curbs, cars)``
    of them at the first curbs and the rest behind them; the goal is car i at curb i,
    the remaining cars behind cars 0, 1, ...
    """
    problem = make_classical_problem(num_curbs, num_cars, seed=seed)
    problem = problem.replace("    (= (total-cost) 0)\n", "")
    return problem.replace("(:metric minimize (total-cost))", "(:metric minimize (total-time))")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Parking PDDL problem.")
    parser.add_argument("-c", "--num-curbs", type=int, required=True)
    parser.add_argument("-n", "--num-cars", type=int, required=True)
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
