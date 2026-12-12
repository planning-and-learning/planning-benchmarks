#!/usr/bin/env python3
# Reconstructed from the IPC 2011 and 2014 Temporal Machine Shop tasks (Frederic Maris and
# Pierre Regnier; no generator was published): one kiln of type (either kiln8 kiln20),
# pieces of three ceramic types (2n, 3n and 5n in the IPC tasks) and a goal that bakes a
# random perfect matching of all pieces into structures.

from __future__ import annotations

import argparse
import random
import sys


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(num_type1: int, num_type2: int, num_type3: int, seed: int | None = None) -> str:
    """Generate a Temporal Machine Shop task.

    The pieces (``pone*``, ``ptwo*``, ``pthree*``) are shuffled and paired up; each
    pair, in shuffled order, is a ``baked-structure`` goal, so every piece is in
    exactly one goal. The total number of pieces must be even.
    """
    for name, value in (("num_type1", num_type1), ("num_type2", num_type2), ("num_type3", num_type3)):
        if not _is_int(value) or value < 0:
            raise ValueError(f"{name} must be an integer at least 0")
    total = num_type1 + num_type2 + num_type3
    if total < 2 or total % 2:
        raise ValueError("the number of pieces must be even and at least 2")

    rng = random.Random(seed)
    pieces = [
        (f"p{word}{i}", f"piecetype{kind}")
        for kind, word, count in ((1, "one", num_type1), (2, "two", num_type2), (3, "three", num_type3))
        for i in range(count)
    ]
    order = [name for name, _ in pieces]
    rng.shuffle(order)
    objects = ["    kiln0 - (either kiln8 kiln20)"]
    objects += [f"    {name} - {kind}" for name, kind in pieces]
    goals = [f"     (baked-structure {order[i]} {order[i + 1]})" for i in range(0, total, 2)]
    nl = "\n"
    return (f"""(define (problem tms-{num_type1}-{num_type2}-{num_type3})
 (:domain domain-tms-2-3-light)
 (:objects
{nl.join(objects)})
 (:init
  (energy)
)
 (:goal
  (and
{nl.join(goals)}
))
 (:metric minimize (total-time))
)
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a Temporal Machine Shop PDDL problem.")
    parser.add_argument("--num-type1", type=int, required=True)
    parser.add_argument("--num-type2", type=int, required=True)
    parser.add_argument("--num-type3", type=int, required=True)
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
