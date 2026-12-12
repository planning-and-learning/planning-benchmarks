#!/usr/bin/env python3
# Wrapper of classical/ipc/sokoban (random solvable levels in the IPC encoding of
# pddl-generators sokoban/build-problems.py) for the IPC 2008/2011 temporal
# encoding (`sokoban-temporal`): the IPC tasks are hand-made multi-player levels,
# square ("multiban") and hexagonal ("hexoban"); no action costs, minimising
# total-time.

from __future__ import annotations

import argparse
import sys

from pypddl_datasets.generators.classical.ipc.sokoban.generator import make_problem as make_classical_problem

GRIDS = ("square", "hex")


def make_problem(
    width: int,
    height: int,
    num_floor: int,
    num_stones: int,
    num_players: int,
    seed: int | None = None,
    grid: str = "square",
    num_pulls: int | None = None,
) -> str:
    """Generate a solvable temporal Sokoban task.

    A connected floor of ``num_floor`` cells inside a ``width`` x ``height`` box
    (``grid="hex"``: Hexoban, six directions); stones start on their goals and are
    scrambled by up to ``num_pulls`` reverse pushes (default 20 per stone) made by
    all ``num_players`` players. See classical/ipc/sokoban for the details.
    """
    if grid not in GRIDS:
        raise ValueError(f"grid must be one of {', '.join(GRIDS)}")
    problem = make_classical_problem(
        width, height, num_floor, num_stones, seed=seed, num_pulls=num_pulls, grid=grid, num_players=num_players
    )
    problem = problem.replace("    (= (total-cost) 0)\n", "")
    problem = problem.replace("(:domain sokoban-sequential)", "(:domain sokoban-temporal)")
    return problem.replace("(:metric minimize (total-cost))", "(:metric minimize (total-time))")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a solvable temporal Sokoban PDDL problem.")
    parser.add_argument("-x", "--width", type=int, required=True, help="level width including walls")
    parser.add_argument("-y", "--height", type=int, required=True, help="level height including walls")
    parser.add_argument("-f", "--num-floor", type=int, required=True, help="connected floor cells")
    parser.add_argument("-b", "--num-stones", type=int, required=True)
    parser.add_argument("-p", "--num-players", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-g", "--grid", choices=GRIDS, default="square", help="square (multiban) or hex (hexoban)")
    parser.add_argument("--num-pulls", type=int, help="random reverse pushes (default: 20 * num_stones)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
