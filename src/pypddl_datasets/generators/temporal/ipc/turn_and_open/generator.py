#!/usr/bin/env python3
# Reconstructed from the IPC 2011 and 2014 temporal Turn and Open tasks (no generator was
# published): rooms in a corridor joined by closed doors, two-gripper robots and balls at
# uniform rooms, every ball to be brought to a uniform room.

from __future__ import annotations

import argparse
import random
import sys


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(num_robots: int, num_rooms: int, num_balls: int, seed: int | None = None) -> str:
    """Generate a Turn and Open task.

    Rooms ``room1..`` form a corridor; ``door<i>`` joins ``room<i>`` and ``room<i+1>``
    and starts closed. Robots start in uniform rooms with free grippers ``rgripper<r>``
    and ``lgripper<r>``; balls start and must end in uniform rooms (which may coincide).
    """
    for name, value, minimum in (
        ("num_robots", num_robots, 1),
        ("num_rooms", num_rooms, 2),
        ("num_balls", num_balls, 1),
    ):
        if not _is_int(value) or value < minimum:
            raise ValueError(f"{name} must be an integer at least {minimum}")

    rng = random.Random(seed)
    robots = range(1, num_robots + 1)
    doors = range(1, num_rooms)
    balls = range(1, num_balls + 1)
    init = [f"(closed door{d})" for d in doors]
    for d in doors:
        init += [f"(connected room{d} room{d + 1} door{d})", f"(connected room{d + 1} room{d} door{d})"]
    for r in robots:
        init += [
            f"(at-robby robot{r} room{rng.randint(1, num_rooms)})",
            f"(free robot{r} rgripper{r})",
            f"(free robot{r} lgripper{r})",
        ]
    init += [f"(at ball{b} room{rng.randint(1, num_rooms)})" for b in balls]
    goals = [f"(at ball{b} room{rng.randint(1, num_rooms)})" for b in balls]
    nl = "\n"
    return (f"""(define (problem turnandopen-{num_robots}-{num_rooms}-{num_balls})
(:domain turnandopen-strips)
(:objects {" ".join(f"robot{r}" for r in robots)} - robot
{" ".join(f"rgripper{r} lgripper{r}" for r in robots)} - gripper
{" ".join(f"room{i}" for i in range(1, num_rooms + 1))} - room
{" ".join(f"door{d}" for d in doors)} - door
{" ".join(f"ball{b}" for b in balls)} - object)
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
    parser = argparse.ArgumentParser(description="Generate a temporal Turn and Open PDDL problem.")
    parser.add_argument("-r", "--num-robots", type=int, required=True)
    parser.add_argument("-n", "--num-rooms", type=int, required=True)
    parser.add_argument("-b", "--num-balls", type=int, required=True)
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
