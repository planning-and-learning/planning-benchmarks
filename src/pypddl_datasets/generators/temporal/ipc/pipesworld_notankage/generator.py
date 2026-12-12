#!/usr/bin/env python3
# Wrapper of classical/ipc/pipesworld_notankage (the reconstruction of the IPC 2004 generator, which
# is not public) plus the temporal parts of the IPC 2004 temporal tasks: pipe speeds, the total-time
# metric and, for the deadlines variant, `deliverable` facts with timed-initial-literal deadlines.
# The IPC deadlines come from a reference plan; here they are a lower bound on the delivery time
# plus uniform slack (reconstruction, see README.md).

from __future__ import annotations

import argparse
import random
import re
import sys

from pypddl_datasets.generators.classical.ipc.pipesworld_tankage.generator import NETWORKS
from pypddl_datasets.generators.classical.ipc.pipesworld_tankage.generator import make_problem as make_strips_problem

VARIANTS = ("time", "deadlines")


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def add_speeds(problem: str, network: int) -> str:
    """Insert `(= (speed s) n)` for every pipe; as in all IPC tasks the speed is the pipe length."""
    speeds = [f"(= (speed s{a}{b}) {n})" for a, b, n in NETWORKS[network]]
    return problem.replace("(:init\n    ", "(:init\n    " + "\n    ".join(speeds) + "\n    ", 1)


def goal_deadlines(problem: str, network: int, rng: random.Random) -> list[tuple[str, str, float]]:
    """(batch, area, deadline) for every goal: earliest possible arrival plus slack uniform in [0, 3 * goals].

    A push or pop through a pipe holding n batches takes 2/n, so a batch crosses it in (n+1) * 2/n; a
    batch starting in a pipe leaves it after the pushes or pops still between it and the pipe end.
    """
    init, goal = problem.split("(:goal", 1)
    on = dict(re.findall(r"\(on (b\d+) (a\d+)\)", init))
    first = {pipe: batch for batch, pipe in re.findall(r"\(first (b\d+) (s\d+)\)", init)}
    after = {prev: nxt for nxt, prev in re.findall(r"\(follow (b\d+) (b\d+)\)", init)}
    pipes = [(f"a{a}", f"a{b}", n, f"s{a}{b}") for a, b, n in NETWORKS[network]]
    contents: dict[str, list[str]] = {}
    for *_, pipe in pipes:
        contents[pipe] = [first[pipe]]
        while contents[pipe][-1] in after:
            contents[pipe].append(after[contents[pipe][-1]])
    goals = re.findall(r"\(on (b\d+) (a\d+)\)", goal)
    deadlines: list[tuple[str, str, float]] = []
    for batch, area in goals:
        arrival = {on[batch]: 0.0} if batch in on else {}
        for source, target, n, pipe in pipes:
            if batch in contents[pipe]:
                i = contents[pipe].index(batch)
                arrival = {target: (n - i) * 2 / n, source: (i + 1) * 2 / n}
        for _ in pipes:  # ponytail: Bellman-Ford over at most five areas
            for source, target, n, _pipe in pipes:
                for here, there in ((source, target), (target, source)):
                    if here in arrival:
                        arrival[there] = min(arrival.get(there, float("inf")), arrival[here] + (n + 1) * 2 / n)
        deadlines.append((batch, area, round(arrival[area] + 0.1 + rng.uniform(0, 3 * len(goals)), 1)))
    return deadlines


def make_problem(
    network: int,
    num_batches: int,
    num_goals: int,
    seed: int | None = None,
    variant: str = "time",
) -> str:
    """Generate a temporal Pipesworld task without tankage.

    The task of classical/ipc/pipesworld_notankage plus `(= (speed s) n)` for every pipe holding n
    batches and the total-time metric. ``variant="deadlines"`` adds `(deliverable b)` for every batch
    and, per goal batch, a timed initial literal `(at t (not (deliverable b)))` (``goal_deadlines``).
    """
    for name, value in (("network", network), ("num_batches", num_batches), ("num_goals", num_goals)):
        if not _is_int(value):
            raise ValueError(f"{name} must be an integer")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    problem = add_speeds(make_strips_problem(network, num_batches, num_goals, tankage=None, seed=seed), network)
    if variant == "deadlines":
        deadlines = goal_deadlines(problem, network, random.Random(seed))
        facts = [f"(deliverable b{b})" for b in range(num_batches)]
        facts += [f"(at {t} (not (deliverable {batch})))" for batch, _, t in deadlines]
        problem = problem.replace("(:init\n    ", "(:init\n    " + "\n    ".join(facts) + "\n    ", 1)
    return problem.rstrip()[:-1].rstrip() + "\n  (:metric minimize (total-time)))\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal IPC-2004 Pipesworld (no tankage) PDDL problem.")
    parser.add_argument("-n", "--network", type=int, required=True, help="IPC network 1-5")
    parser.add_argument("-b", "--num-batches", type=int, required=True)
    parser.add_argument("-g", "--num-goals", type=int, required=True)
    parser.add_argument("--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="time")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
