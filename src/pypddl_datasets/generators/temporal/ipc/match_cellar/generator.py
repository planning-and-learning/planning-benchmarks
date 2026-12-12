#!/usr/bin/env python3
# Reconstructed from the IPC 2011 and 2014 temporal Match Cellar tasks (no generator was
# published): every match unused, the hand free, every fuse to be mended. IPC 2011 uses
# n matches and 2n fuses, IPC 2014 n matches and n + 4 fuses.

from __future__ import annotations

import argparse
import sys


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(num_matches: int, num_fuses: int) -> str:
    """Generate a Match Cellar task with ``num_matches`` matches and ``num_fuses`` fuses to mend."""
    for name, value in (("num_matches", num_matches), ("num_fuses", num_fuses)):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    matches = " ".join(f"match{i}" for i in range(num_matches))
    fuses = " ".join(f"fuse{i}" for i in range(num_fuses))
    unused = "\n".join(f"  (unused match{i})" for i in range(num_matches))
    goals = "\n".join(f"     (mended fuse{i})" for i in range(num_fuses))
    return (f"""(define (problem matchcellar-{num_matches}-{num_fuses})
 (:domain matchcellar)
 (:objects
    {matches} - match
    {fuses} - fuse
)
 (:init
  (handfree)
{unused}
)
 (:goal
  (and
{goals}
))
 (:metric minimize (total-time))
)
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Match Cellar PDDL problem.")
    parser.add_argument("-m", "--num-matches", type=int, required=True)
    parser.add_argument("-f", "--num-fuses", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
