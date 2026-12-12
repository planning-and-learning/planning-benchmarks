#!/usr/bin/env python3
# Wrapper of classical/ipc/storage (port of pddl-generators storage/main.cpp, the IPC 2006
# Storage generator) plus the total-time metric of IPC 2006 Storage Time (also IPC 2011/2014
# temporal satisficing); for Storage TimeConstraints the crate compatibilities and the three
# constraint levels are reconstructed from the IPC 2006 tasks.

from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter

from pypddl_datasets.generators.classical.ipc.storage.generator import make_problem as make_strips_problem

VARIANTS = ("time", "constraints")


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _constraints(num_crates: int, max_depot_areas: int, level: int, rng: random.Random) -> list[str]:
    stored = "(exists (?d{} - depot) (in crate{} ?d{}))"
    lines = ["(forall (?c - crate) (at end (exists (?d - depot) (in ?c ?d))))"]
    if level == 3:
        lines.append("(forall (?c - crate) (at-most-once (exists (?h - hoist) (lifting ?h ?c))))")
    if level >= 2:
        first = 2 if num_crates > 2 and rng.random() < 1 / 3 else 1
        lines += [
            f"(sometime-before {stored.format(1, a, 1)}\n\t\t\t {stored.format(2, b, 2)})"
            for a in range(min(first, num_crates - 1))
            for b in range(first, num_crates)
        ]
        lines.append(f"(forall (?c - crate) (within {8 * max_depot_areas + 18} (exists (?d - depot) (in ?c ?d))))")
    if level == 3:
        lines.append(
            "(forall (?h - hoist) (always-within 3.5 (at ?h loadarea)\n\t\t\t\t\t "
            "(exists (?a - storearea ?d - depot) (and (at ?h ?a) (in ?a ?d)))))"
        )
    return lines


def make_problem(
    num_crates: int,
    num_hoists: int,
    num_store_areas: int,
    num_depots: int = 1,
    num_containers: int | None = None,
    seed: int | None = None,
    variant: str = "time",
    level: int = 3,
) -> str:
    """Generate a temporal Storage task.

    Depots, hoists, containers and goals follow classical/ipc/storage. ``time`` adds
    ``(:metric minimize (total-time))``. ``constraints`` (``loadarea`` is a domain
    constant there) moves the goal into an ``at end`` constraint, makes crates
    compatible within ceil(crates / 5) balanced groups of consecutive crates, and by
    ``level`` adds (2) ``sometime-before`` pairs (the first one or two crates against
    the rest) and a ``within`` deadline of 8 x (largest depot's areas) + 18, and (3)
    ``at-most-once`` lifting per crate and ``always-within 3.5`` for hoists leaving
    ``loadarea``.
    """
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    if not _is_int(level) or not 1 <= level <= 3:
        raise ValueError("level must be an integer in 1..3")
    rng = random.Random(seed)
    # validates the sizes
    problem = make_strips_problem(
        num_crates, num_hoists, num_store_areas, num_depots, num_containers, seed=rng.getrandbits(32)
    )
    metric = "(:metric minimize (total-time))\n)\n"
    if variant == "time":
        problem = problem.replace("(:domain storage-propositional)", "(:domain storage-time)")
        return problem.rstrip()[:-1] + "\n" + metric

    problem = problem.replace("(:domain storage-propositional)", "(:domain storage-timeconstraints)")
    problem = problem.replace("\n\tloadarea - transitarea)", ")").replace("\tloadarea ", "\t")
    init, _ = problem.split("\n\n(:goal", 1)
    groups = -(-num_crates // 5)
    group = [i * groups // num_crates for i in range(num_crates)]
    compatible = [
        f"\t(compatible crate{a} crate{b})\n\t(compatible crate{b} crate{a})"
        for a in range(num_crates)
        for b in range(a + 1, num_crates)
        if group[a] == group[b]
    ]
    max_areas = max(Counter(re.findall(r"\(in depot\d+-\d+-\d+ (depot\d+)\)", init)).values())
    constraints = "\n\n\t".join(_constraints(num_crates, max_areas, level, rng))
    return (
        init.rstrip()[:-1]
        + "".join("\n" + fact for fact in compatible)
        + f")\n\n(:goal (and))\n\n(:constraints (and\n\t{constraints}))\n\n{metric}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Storage PDDL problem.")
    parser.add_argument("-c", "--num-crates", type=int, required=True)
    parser.add_argument("-n", "--num-hoists", type=int, required=True)
    parser.add_argument("-a", "--num-store-areas", type=int, required=True, help="store areas over all depots")
    parser.add_argument("-d", "--num-depots", type=int, default=1)
    parser.add_argument("-o", "--num-containers", type=int, help="default: ceil(crates / 4)")
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="time")
    parser.add_argument("--level", type=int, default=3, help="constraint level 1-3 (variant constraints)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
