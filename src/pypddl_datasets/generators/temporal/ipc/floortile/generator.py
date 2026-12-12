#!/usr/bin/env python3
# Wrapper of classical/ipc/floortile (port of pddl-generators
# floortile/floortile-generator.py by Tomas de la Rosa) for the IPC 2011/2014
# temporal encoding: the same grids and robots, without action costs,
# minimising total-time.

from __future__ import annotations

import argparse
import sys

from pypddl_datasets.generators.classical.ipc.floortile.generator import make_problem as make_classical_problem


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(num_rows: int, num_columns: int, num_robots: int, seed: int | None = None) -> str:
    """Generate a temporal Floortile task.

    ``num_rows`` x ``num_columns`` tiles to paint in a checkerboard plus a free row 0;
    robots start in distinct columns at uniform rows, alternately holding white and black.
    """
    for name, value in (("num_rows", num_rows), ("num_columns", num_columns), ("num_robots", num_robots)):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    if num_robots > num_columns:
        raise ValueError("num_robots must be at most num_columns")
    problem = make_classical_problem(num_rows, num_columns, num_robots, seed=seed)
    assert problem is not None
    problem = problem.replace("    (= (total-cost) 0)\n", "")
    return problem.replace("(:metric minimize (total-cost))", "(:metric minimize (total-time))")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Floortile PDDL problem.")
    parser.add_argument("-r", "--num-rows", type=int, required=True, help="rows to paint")
    parser.add_argument("-c", "--num-columns", type=int, required=True)
    parser.add_argument("-n", "--num-robots", type=int, required=True)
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
