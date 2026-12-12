#!/usr/bin/env python3
# Wrapper of classical/ipc/pegsol for the IPC 2008/2011 temporal encoding
# (`pegsolitaire-temporal`): the same random solvable positions on the English
# board, without action costs and `move-ended`, minimising total-time.

from __future__ import annotations

import argparse
import sys

from pypddl_datasets.generators.classical.ipc.pegsol.generator import make_problem as make_classical_problem


def make_problem(num_pegs: int, seed: int | None = None) -> str:
    """Generate a temporal Peg Solitaire task with ``num_pegs`` pegs, goal: one peg on the centre."""
    problem = make_classical_problem(num_pegs, seed=seed)
    problem = problem.replace("        (= (total-cost) 0)\n", "").replace("        (move-ended)\n", "")
    problem = problem.replace("pegsolitaire-sequential", "pegsolitaire-temporal")
    return problem.replace("(:metric minimize (total-cost))", "(:metric minimize (total-time))")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Peg Solitaire PDDL problem.")
    parser.add_argument("-n", "--num-pegs", type=int, required=True, help="pegs on the board, 1..32")
    parser.add_argument("-s", "--seed", type=int)
    args = parser.parse_args(argv)
    try:
        problem = make_problem(args.num_pegs, args.seed)
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
