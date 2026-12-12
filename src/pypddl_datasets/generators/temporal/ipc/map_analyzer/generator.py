#!/usr/bin/env python3
# Reconstructed from the IPC 2014 temporal Map Analyzer tasks (Mauro Vallati; no generator
# was published). The tasks follow pddl-generators citycar/generator.py (see
# classical/ipc/citycar) with only straight connections, a distance in 1..100 per
# connection and a speed in 1..15 per car.

from __future__ import annotations

import argparse
import random
import sys


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_rows: int, num_columns: int, num_cars: int, num_garages: int, seed: int | None = None
) -> str:
    """Generate a Map Analyzer task on a ``num_rows`` x ``num_columns`` junction grid.

    Horizontal and vertical neighbours are connected both ways with a symmetric
    distance uniform in 1..100; ``num_rows + 2`` roads are available and every
    junction is clear. Garages sit at uniform junctions of row 0, each car starts in
    a uniform garage, has speed uniform in 1..15 and must arrive at a uniform junction
    of the last row. Build time 5, remove time 3, arrive and start time 1.
    """
    for name, value, minimum in (
        ("num_rows", num_rows, 2),
        ("num_columns", num_columns, 2),
        ("num_cars", num_cars, 1),
        ("num_garages", num_garages, 1),
    ):
        if not _is_int(value) or value < minimum:
            raise ValueError(f"{name} must be an integer at least {minimum}")

    rng = random.Random(seed)

    def j(row: int, column: int) -> str:
        return f"junction{row}-{column}"

    roads = [f"road{r}" for r in range(num_rows + 2)]
    init = ["(= (build-time) 5)", "(= (remove-time) 3)", "(= (arrived-time) 1)", "(= (start-time) 1)"]
    init += [f"(= (speed car{c}) {rng.randint(1, 15)})" for c in range(num_cars)]
    init += [f"(available {road})" for road in roads]
    pairs = [(j(r, c), j(r, c + 1)) for r in range(num_rows) for c in range(num_columns - 1)]
    pairs += [(j(r, c), j(r + 1, c)) for c in range(num_columns) for r in range(num_rows - 1)]
    for a, b in pairs:
        distance = rng.randint(1, 100)
        init += [
            f"(connected {a} {b})",
            f"(connected {b} {a})",
            f"(= (distance {a} {b}) {distance})",
            f"(= (distance {b} {a}) {distance})",
        ]
    init += [f"(clear {j(r, c)})" for r in range(num_rows) for c in range(num_columns)]
    init += [f"(at_garage garage{g} {j(0, rng.randrange(num_columns))})" for g in range(num_garages)]
    init += [f"(starting car{c} garage{rng.randrange(num_garages)})" for c in range(num_cars)]
    goals = [f"(arrived car{c} {j(num_rows - 1, rng.randrange(num_columns))})" for c in range(num_cars)]

    junctions = "\n".join(" ".join(j(r, c) for c in range(num_columns)) for r in range(num_rows))
    nl = "\n"
    return (f"""(define (problem citycar-{num_rows}-{num_columns}-{num_cars})
(:domain mapanalyzer)
(:objects
{junctions} - junction
{" ".join(f"car{c}" for c in range(num_cars))} - car
{" ".join(f"garage{g}" for g in range(num_garages))} - garage
{" ".join(roads)} - road
)
(:init
{nl.join(init)}
)
(:goal
(and
{nl.join(goals)}
)
)
(:metric minimize (total-time))
)
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Map Analyzer PDDL problem.")
    parser.add_argument("num_rows", type=int)
    parser.add_argument("num_columns", type=int)
    parser.add_argument("num_cars", type=int)
    parser.add_argument("num_garages", type=int)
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
