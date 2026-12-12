#!/usr/bin/env python3
# TPP MetricTime generator: roads, depot links and truck depots from classical/ipc/tpp
# (port of pddl-generators tpp/tpp.c, the IPC 2006 generator); supplies, prices, costs,
# rebates and the constraint levels reconstructed from the IPC 2006 MetricTime and
# MetricTimeConstraints tasks (tpp.c has no metric-time mode).

from __future__ import annotations

import argparse
import random
import re
import sys

from pypddl_datasets.generators.classical.ipc.tpp.generator import make_problem as make_strips_problem

VARIANTS = ("metric_time", "constraints")
DOMAINS = {"metric_time": "tpp-metrictime", "constraints": "tpp-metrictimeconstraints"}


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _pairs(order: list[str], count: int, rng: random.Random) -> list[tuple[str, str]]:
    """Up to ``count`` distinct pairs (earlier, later) of ``order``."""
    pairs: set[tuple[str, str]] = set()
    for _ in range(count):
        i, j = sorted(rng.sample(range(len(order)), 2))
        pairs.add((order[i], order[j]))
    return sorted(pairs)


def make_problem(
    num_markets: int,
    num_goods: int,
    num_trucks: int,
    num_depots: int = 1,
    seed: int | None = None,
    variant: str = "metric_time",
    level: int = 3,
) -> str:
    """Generate a TPP MetricTime task.

    The market roads (complete graph minus random connectivity-preserving cuts), one
    market per depot and the trucks' depots follow classical/ipc/tpp; ``constraints``
    connects all places, as its IPC tasks. Each road has a drive cost
    uniform in 1..999 and drive time 3 x cost; each market a rebate rate uniform in
    0.75..0.90. A good is sold at one uniform market and each other with probability
    1/2, quantity 1..20, price 1..50; its request is uniform in 1..total supply. The
    metric weighs total cost by 1.0..1.9 against total time. ``constraints`` adds by
    ``level`` (1) ``always`` orderings of stored goods, (2) ``at-most-once`` visits
    and ``sometime-before`` orderings, (3) ``always-within`` limits on carrying a good;
    all orderings follow one random storage order of the goods, so they agree.
    """
    for name, value in (
        ("num_markets", num_markets), ("num_goods", num_goods), ("num_trucks", num_trucks), ("num_depots", num_depots)
    ):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    if not _is_int(level) or not 1 <= level <= 3:
        raise ValueError("level must be an integer in 1..3")

    rng = random.Random(seed)
    strips = make_strips_problem(num_goods, num_markets, num_trucks, num_depots, 1, seed=rng.getrandbits(32))
    markets = [f"market{i}" for i in range(1, num_markets + 1)]
    depots = [f"depot{i}" for i in range(1, num_depots + 1)]
    goods = [f"goods{i}" for i in range(1, num_goods + 1)]
    trucks = re.findall(r"\(at (truck\d+) (depot\d+)\)", strips)
    if variant == "constraints":
        # complete: every market pair and every depot-market pair
        roads = [(a, b) for i, a in enumerate(markets) for b in markets[i + 1 :]]
        roads += [(d, m) for d in depots for m in markets]
    else:
        roads = [(a, b) for a, b in re.findall(r"\(connected (market\d+) (market\d+)\)", strips) if a < b]
        roads += re.findall(r"\(connected (depot\d+) (market\d+)\)", strips)

    sale: dict[str, dict[str, tuple[int, int]]] = {}  # good -> market -> (quantity, price)
    for g in goods:
        forced = rng.choice(markets)
        sale[g] = {m: (rng.randint(1, 20), rng.randint(1, 50)) for m in markets if m == forced or rng.random() < 0.5}
    supply = {g: sum(q for q, _ in sale[g].values()) for g in goods}
    request = {g: rng.randint(1, supply[g]) for g in goods}
    cost = {road: rng.randint(1, 999) for road in roads}

    init: list[str] = []
    for g in goods:
        for m in markets:
            quantity, price = sale[g].get(m, (0, 0))
            init += [f"(= (price {g} {m}) {price})"] if quantity else []
            init += [f"(= (ready-to-load {g} {m}) 0)", f"(= (on-sale {g} {m}) {quantity})"]
    for (a, b), c in cost.items():
        init += [f"(connected {a} {b})", f"(connected {b} {a})"]
        init += [f"(= (drive-cost {x} {y}) {c:.2f})" for x, y in ((a, b), (b, a))]
        init += [f"(= (drive-time {x} {y}) {3 * c:.2f})" for x, y in ((a, b), (b, a))]
    for truck, depot in trucks:
        init += [f"(= (loaded {g} {truck}) 0)" for g in goods] + [f"(at {truck} {depot})"]
    init += [f"(= (stored {g}) 0)" for g in goods] + ["(= (total-cost) 0)"]
    init += [f"(= (rebate-rate {m}) {rng.randint(75, 90) / 100:.2f})" for m in markets]
    init += [f"(= (bought {g}) 0)" for g in goods] + [f"(= (request {g}) {request[g]})" for g in goods]
    goal = [f"(>= (stored {g}) (request {g}))" for g in goods]

    constraints = ""
    if variant == "constraints":
        order = rng.sample(goods, num_goods)  # storage order: earlier goods are stored first
        lines: list[str] = []
        if level >= 2:
            lines.append("(forall (?m - market ?t - truck) (at-most-once (at ?t ?m)))")
        if num_goods >= 4:
            lines += [
                f"(always (>= (stored {a}) (stored {b})))"
                for a, b in _pairs(order, rng.randint(1, max(1, num_goods // 3)), rng)
                if supply[a] >= request[b]
            ]
        if level == 3:
            for g in rng.sample(goods, min(3, 1 + num_goods // 5, num_goods)):
                limit = max(3 * cost[d, m] for d in depots for m in sale[g]) + rng.randint(50, 150)
                lines.append(
                    f"(forall (?t - truck)\n\t   (always-within {limit:.2f} (> (loaded {g} ?t) 0)\n"
                    f"\t      (= (loaded {g} ?t) 0)))"
                )
        if level >= 2 and num_goods >= 2:
            for b, a in _pairs(order, max(1, num_goods // 3), rng):
                fluent = "bought" if rng.random() < 0.25 else "stored"
                lines.append(f"(sometime-before (> (stored {a}) 0)\n\t\t\t (>= ({fluent} {b}) (request {b})))")
        constraints = "(:constraints (and" + "".join(f"\n\t{line}" for line in lines) + "))\n\n"

    weight = rng.randint(10, 19) / 10
    nl = "\n\t"
    return f"""(define (problem tpp-m{num_markets}-g{num_goods}-t{num_trucks}-d{num_depots})
(:domain {DOMAINS[variant]})
(:objects
\t{" ".join(markets)} - market
\t{" ".join(depots)} - depot
\t{" ".join(t for t, _ in trucks)} - truck
\t{" ".join(goods)} - goods)

(:init
\t{nl.join(init)})

(:goal (and
\t{nl.join(goal)}))

{constraints}(:metric minimize (+ (* {weight} (total-cost))(total-time)))
)
""".lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a TPP MetricTime PDDL problem.")
    parser.add_argument("-m", "--num-markets", type=int, required=True)
    parser.add_argument("-g", "--num-goods", type=int, required=True)
    parser.add_argument("-t", "--num-trucks", type=int, required=True)
    parser.add_argument("-d", "--num-depots", type=int, default=1)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="metric_time")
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
