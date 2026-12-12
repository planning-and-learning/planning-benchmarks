#!/usr/bin/env python3
# Wrapper of classical/ipc/openstacks (order/product matrix, port of pddl-generators
# openstacks/generator.py) plus the temporal parts reconstructed from the IPC tasks:
# IPC 2006 Openstacks Time / MetricTime and IPC 2008 temporal ADL / ADL numeric-fluents
# (product make times, stack limit, metric). No temporal generator is published.

from __future__ import annotations

import argparse
import random
import re
import sys

from pypddl_datasets.generators.classical.ipc.openstacks.generator import make_problem as make_matrix_problem

VARIANTS = ("time", "metric_time", "adl", "adl_numeric")
DOMAINS = {
    "time": "openstacks-time",
    "metric_time": "openstacks-complex",
    "adl": "openstacks-time-adl",
    "adl_numeric": "openstacks-time-numeric-adl",
}


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _greedy_stacks(includes: dict[int, set[int]], num_products: int) -> int:
    """Open stacks of a greedy product sequence (next: the product starting the fewest
    new orders): enough stacks to make the task solvable."""
    remaining = {o: set(ps) for o, ps in includes.items()}
    started: set[int] = set()
    unmade = set(range(1, num_products + 1))
    worst = 0
    while unmade:
        p = min(unmade, key=lambda q: (sum(1 for o, ps in includes.items() if q in ps and o not in started), q))
        unmade.remove(p)
        started |= {o for o, ps in includes.items() if p in ps}
        worst = max(worst, sum(1 for o in started if remaining[o]))
        for o in started:
            remaining[o].discard(p)
    return worst


def make_problem(
    num_orders: int,
    num_products: int,
    density: int,
    seed: int | None = None,
    variant: str = "time",
    num_stacks: int | None = None,
) -> str:
    """Generate a temporal Openstacks task.

    The matrix comes from classical/ipc/openstacks: IPC 2006 variants (``time``,
    ``metric_time``) use its ``uniform`` model (``density`` = percentage of ones, as
    the Challenge matrices), IPC 2008 variants (``adl``, ``adl_numeric``) its
    ``clustered`` model (``density`` = upstream parameter). Make times are
    ``num_orders`` x 1..10 (2006) or 10 x 1..10 (2008). The stack limit defaults to
    the IPC rule (orders - 2 in 2006, orders - 1 - (orders - 1) // 10 in 2008), raised
    to the open stacks of a greedy product sequence, so every task is solvable.
    ``metric_time`` has no limit but weighs ``max-in-use`` by a half-integer uniform
    in [0.75, 5] x orders against total time.
    """
    for name, value in (("num_orders", num_orders), ("num_products", num_products), ("density", density)):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    if num_stacks is not None and (not _is_int(num_stacks) or num_stacks < 1):
        raise ValueError("num_stacks must be an integer at least 1")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    ipc2006 = variant in ("time", "metric_time")
    if ipc2006 and density > 100:
        raise ValueError("density must be at most 100")

    rng = random.Random(seed)
    matrix = make_matrix_problem(
        num_products, num_orders, density, seed=rng.getrandbits(32), model="uniform" if ipc2006 else "clustered"
    )
    includes: dict[int, set[int]] = {o: set() for o in range(1, num_orders + 1)}
    for o, p in re.findall(r"\(includes o(\d+) p(\d+)\)", matrix):
        includes[int(o)].add(int(p))
    unit = num_orders if ipc2006 else 10
    make_times = [unit * rng.randint(1, 10) for _ in range(num_products)]
    if num_stacks is None:
        rule = num_orders - 2 if ipc2006 else num_orders - 1 - (num_orders - 1) // 10
        num_stacks = max(rule, _greedy_stacks(includes, num_products), 1)

    init: list[str] = []
    counts = ""
    if variant in ("time", "adl"):
        counts = " ".join(f"n{i}" for i in range(num_stacks + 1)) + " - count\n  "
        init += [f"(next-count n{i} n{i + 1})" for i in range(num_stacks)] + [f"(stacks-avail n{num_stacks})"]
    for o in range(1, num_orders + 1):
        init.append(f"(waiting o{o}) " + " ".join(f"(includes o{o} p{p})" for p in sorted(includes[o])))
    init += [f"(= (make-time p{p + 1}) {t})" for p, t in enumerate(make_times)]
    metric = "(total-time)"
    if variant == "metric_time":
        init += ["(= (stacks-in-use) 0)", "(= (max-in-use) 0)"]
        weight = rng.randint(round(1.5 * num_orders), 10 * num_orders) / 2
        metric = f"(+ (* {weight:g} (max-in-use)) (total-time))"
    elif variant == "adl_numeric":
        init += ["(= (stacks-in-use) 0)", f"(= (max-stacks) {num_stacks})"]

    nl = "\n  "
    return f"""(define (problem os-{variant}-o{num_orders}-p{num_products}-d{density})
(:domain {DOMAINS[variant]})
(:objects
  {counts}{" ".join(f"o{o}" for o in range(1, num_orders + 1))} - order
  {" ".join(f"p{p}" for p in range(1, num_products + 1))} - product)
(:init
  {nl.join(init)})
(:goal (and
  {nl.join(f"(shipped o{o})" for o in range(1, num_orders + 1))}))
(:metric minimize {metric})
)
""".lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Openstacks PDDL problem.")
    parser.add_argument("-o", "--num-orders", type=int, required=True)
    parser.add_argument("-p", "--num-products", type=int, required=True)
    parser.add_argument(
        "-d", "--density", type=int, required=True, help="percentage of ones (2006) or upstream density (2008)"
    )
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="time")
    parser.add_argument("--num-stacks", type=int, help="stack limit (default: IPC rule, at least what is needed)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
