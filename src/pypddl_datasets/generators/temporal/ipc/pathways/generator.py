#!/usr/bin/env python3
# Wrapper of numeric/ipc/pathwaysmetric (port of pddl-generators pathways/main.c, Yannis Dimopoulos,
# Alfonso Gerevini and Alessandro Saetti, IPC 2006) in the IPC 2006 Pathways-MetricTime encoding:
# durations drive durative actions, a catalysed self-association is written as upstream does (a
# catalyzed-association of the molecule with itself, two need values for the same fluent), and the
# metric is upstream's `-L` one, `(+ (* 25 (- (num-subs) L)) (total-time))`.

from __future__ import annotations

import argparse
import random
import re
import sys

from pypddl_datasets.generators.numeric.ipc.pathwaysmetric.generator import make_problem as make_numeric_problem


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(min_reactions: int, num_goals: int, num_initial: int, seed: int | None = None) -> str:
    """Generate a Pathways-MetricTime task.

    Reactions, quantities, durations and goals as in numeric/ipc/pathwaysmetric. Its self-association
    need (the sum of two draws in 1..4) is split back into upstream's two draws, uniformly among the
    pairs with that sum. ``num_initial`` is upstream's ``-L``, the desired number of initial substances
    subtracted from `num-subs` in the metric.
    """
    for name, value in (("min_reactions", min_reactions), ("num_goals", num_goals), ("num_initial", num_initial)):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    problem = make_numeric_problem(min_reactions, num_goals, seed=seed)
    rng = random.Random(seed)

    def split_need(match: re.Match[str]) -> str:
        molecule, product, total = match.group(1), match.group(2), int(match.group(3))
        first = rng.randint(max(1, total - 4), min(4, total - 1))
        fluent = f"(need-for-catalyzed-association {molecule} {molecule} {product})"
        return f"(= {fluent} {first})\n\t(= {fluent} {total - first})"

    problem = re.sub(r"\(= \(need-for-catalyzed-self-association (\S+) (\S+)\) (\d+)\)", split_need, problem)
    problem = re.sub(r"catalyzed-self-association(-reaction)? (\S+) ", r"catalyzed-association\1 \2 \2 ", problem)
    problem = problem.replace("(:domain pathways-metric)", "(:domain pathways-metrictime)")
    metric = f"(:metric minimize (+ (* 25 (- (num-subs) {num_initial})) (total-time)))"
    return problem.rstrip()[:-1].rstrip() + f"\n\n\n{metric}\n)\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a Pathways-MetricTime PDDL problem.")
    parser.add_argument("-R", "--min-reactions", type=int, required=True, help="min number of reactions in the network")
    parser.add_argument("-G", "--num-goals", type=int, required=True)
    parser.add_argument("-L", "--num-initial", type=int, required=True, help="initial substances in the metric")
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
