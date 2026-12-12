#!/usr/bin/env python3
# Wrapper of classical/ipc/pipesworld_tankage (the reconstruction of the IPC 2004 generator, which is
# not public) plus pipe speeds and the total-time metric of the IPC 2004 temporal tankage tasks (reused
# unchanged as IPC 2006 pipesworld-metric-time). The IPC 2006 constraints variant (Patrik Haslum's
# Pipesworld TimeConstraints, no tank slots) adds `within` goal deadlines and `always-within` trajectory
# constraints; the IPC derived both from reference plans, here they are reconstructed (see README.md).

from __future__ import annotations

import argparse
import random
import re
import sys

from pypddl_datasets.generators.classical.ipc.pipesworld_tankage.generator import NETWORKS
from pypddl_datasets.generators.classical.ipc.pipesworld_tankage.generator import make_problem as make_strips_problem
from pypddl_datasets.generators.temporal.ipc.pipesworld_notankage.generator import add_speeds, goal_deadlines

VARIANTS = ("time", "constraints")
MAX_ALWAYS_WITHIN = 20  # cap of the IPC tasks


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    network: int,
    num_batches: int,
    num_goals: int,
    tankage: int = 50,
    seed: int | None = None,
    variant: str = "time",
) -> str:
    """Generate a temporal Pipesworld task.

    ``variant="time"``: the task of classical/ipc/pipesworld_tankage plus `(= (speed s) n)` for every
    pipe holding n batches and the total-time metric. ``variant="constraints"``: the notankage task
    (``tankage`` is ignored: the domain has no tank slots) with speeds, no metric, `(within t (on b a))`
    for every goal (``goal_deadlines``) and min(20, uniform in [batches/2, batches]) conditional
    deadlines `(always-within t (on b a) phi)`: b reaches a (not initially, not a goal) and then phi
    holds within t (0.1 plus an exponential draw with mean 6), phi one of `(on b' a)`, `(first b s)` or
    `(last b s)` for a pipe s at a, `(follow b b')` or `(follow b' b)`.
    """
    for name, value in (
        ("network", network),
        ("num_batches", num_batches),
        ("num_goals", num_goals),
        ("tankage", tankage),
    ):
        if not _is_int(value):
            raise ValueError(f"{name} must be an integer")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    if variant == "time":
        problem = add_speeds(make_strips_problem(network, num_batches, num_goals, tankage=tankage, seed=seed), network)
        return problem.rstrip()[:-1].rstrip() + "\n  (:metric minimize (total-time)))\n"

    problem = add_speeds(make_strips_problem(network, num_batches, num_goals, tankage=None, seed=seed), network)
    rng = random.Random(seed)
    constraints = [f"(within {t} (on {b} {a}))" for b, a, t in goal_deadlines(problem, network, rng)]
    init, goal = problem.split("(:goal", 1)
    excluded = set(re.findall(r"\(on b\d+ a\d+\)", init)) | set(re.findall(r"\(on b\d+ a\d+\)", goal))
    pipes = [(a, b, f"s{a}{b}") for a, b, _ in NETWORKS[network]]
    areas = sorted({a for a, *_ in pipes} | {b for _, b, _ in pipes})
    count = min(MAX_ALWAYS_WITHIN, rng.randint(num_batches // 2, num_batches))
    while len(constraints) < num_goals + count:
        batch, other = rng.sample(range(num_batches), 2)
        area = rng.choice(areas)
        if f"(on b{batch} a{area})" in excluded:
            continue
        kind = rng.choices(("on", "end", "follow"), (37, 38, 25))[0]
        if kind == "on":
            phi = f"(on b{other} a{area})"
        elif kind == "end":
            pipe = rng.choice([s for a, b, s in pipes if area in (a, b)])
            phi = f"({rng.choice(('first', 'last'))} b{batch} {pipe})"
        else:
            phi = rng.choice((f"(follow b{batch} b{other})", f"(follow b{other} b{batch})"))
        constraints.append(f"(always-within {0.1 + rng.expovariate(1 / 6):.1f} (on b{batch} a{area}) {phi})")
    problem = problem.replace("(:objects", "(:requirements :constraints)\n  (:objects", 1)
    return problem.rstrip()[:-1].rstrip() + "\n  (:constraints (and\n    " + "\n    ".join(constraints) + ")))\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal IPC Pipesworld (tankage) PDDL problem.")
    parser.add_argument("-n", "--network", type=int, required=True, help="IPC network 1-5")
    parser.add_argument("-b", "--num-batches", type=int, required=True)
    parser.add_argument("-g", "--num-goals", type=int, required=True)
    parser.add_argument("-t", "--tankage", type=int, default=50, help="tank slots in percent (default 50)")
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
