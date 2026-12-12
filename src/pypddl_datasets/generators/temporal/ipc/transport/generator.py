#!/usr/bin/env python3
# IPC 2008 temporal numeric Transport. `city` and `two-cities`: wrapper of
# classical/ipc/transport (the pddl-generators city/two-cities generators) plus
# fuel, petrol stations and package sizes; `hubs`: reconstruction of the IPC
# "city-hubs" tasks (no generator was published), after IBM-Labs/
# generalized-temporal-planning-benchmark transport/generator.py (MIT).

from __future__ import annotations

import argparse
import heapq
import math
import random
import re
import sys

from pypddl_datasets.generators.classical.ipc.transport.generator import make_problem as make_classical_problem

KINDS = ("city", "two-cities", "hubs")
AREAS = {"city": (1000, 100), "two-cities": (700, 70)}  # size, min distance

Roads = dict[tuple[str, str], tuple[int, int]]  # (from, to) -> (length, fuel demand)


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _eccentricity(roads: Roads, start: str) -> int:
    """Largest fuel needed to reach a location from ``start`` (Dijkstra)."""
    fuel = {start: 0}
    queue = [(0, start)]
    while queue:
        cost, here = heapq.heappop(queue)
        if cost > fuel[here]:
            continue
        for (a, b), (_, demand) in roads.items():
            if a == here and cost + demand < fuel.get(b, math.inf):
                fuel[b] = cost + demand
                heapq.heappush(queue, (cost + demand, b))
    return max(fuel.values())


def make_problem(
    num_nodes: int,
    num_trucks: int,
    num_packages: int,
    seed: int | None = None,
    kind: str = "city",
    degree: int = 3,
    num_hubs: int = 3,
) -> str:
    """Generate a temporal numeric Transport task.

    ``city``/``two-cities``: the Euclidean road networks, truck and package
    positions and goals of classical/ipc/transport (``num_nodes`` locations per
    city; sizes 1000/100 and 700/70 as in the IPC); road length ceil(d/10), fuel
    ceil(d/5) (highway ceil(d/20)); petrol station at city-loc-1 or at the highway
    ends; trucks start full with capacity 100 and 3 times the largest fuel needed
    from a station; package sizes 1..99.
    ``hubs``: ``num_hubs`` hubs on a ring, each with a petrol station, a city of
    ``num_nodes`` locations and a city truck; ``num_trucks`` hub trucks; packages
    go round-robin from one city to the opposite one; trucks start empty and must
    return.
    """
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    for name, value, minimum in (
        ("num_nodes", num_nodes, 1 if kind == "hubs" else 2),
        ("num_trucks", num_trucks, 1),
        ("num_packages", num_packages, 1),
        ("degree", degree, 1),
        ("num_hubs", num_hubs, 3),
    ):
        if not _is_int(value) or value < minimum:
            raise ValueError(f"{name} must be an integer at least {minimum}")

    rng = random.Random(seed)
    objects: list[str] = []
    init: list[str] = []
    goals: list[str] = []
    roads: Roads = {}
    if kind != "hubs":
        size, min_distance = AREAS[kind]
        strips = make_classical_problem(
            kind, num_nodes, num_trucks, num_packages, degree, size, min_distance, seed=seed, action_costs=True
        )
        for a, b, length in re.findall(r"\(= \(road-length (\S+) (\S+)\) (\d+)\)", strips):
            if (b, a) in roads:
                roads[a, b] = roads[b, a]
            elif a[:6] != b[:6]:  # the two-cities highway: fuel ceil(d / 20) = ceil(length / 2)
                roads[a, b] = (int(length), (int(length) + 1) // 2)
            else:  # length = ceil(d / 10), so fuel ceil(d / 5) is 2 * length or one less
                roads[a, b] = (int(length), 2 * int(length) - rng.randint(0, 1))
        stations = ["city-loc-1"] if kind == "city" else sorted(next(r for r in roads if r[0][:6] != r[1][:6]))
        # 3 times the largest fuel needed from a station within its city
        fuel = 3 * max(_eccentricity({r: v for r, v in roads.items() if r[0][:6] == s[:6]}, s) for s in stations)
        if kind == "two-cities":
            fuel = max(fuel, 2 * roads[stations[0], stations[1]][1])  # twice the highway
        init_part, goal_part = strips.split("(:goal")
        starts = dict(re.findall(r"\(at (\S+) (\S+)\)", init_part))
        targets = dict(re.findall(r"\(at (\S+) (\S+)\)", goal_part))
        objects += [f"{loc} - location" for loc in strips.split("(:objects")[1].split(" - location")[0].split()]
        objects += [f"truck-{i} - vehicle" for i in range(1, num_trucks + 1)]
        objects += [f"package-{i} - package" for i in range(1, num_packages + 1)]
        for package in (f"package-{i}" for i in range(1, num_packages + 1)):
            init += [f"(at {package} {starts[package]})", f"(= (package-size {package}) {rng.randint(1, 99)})"]
            goals.append(f"(at {package} {targets[package]})")
        trucks = [(f"truck-{i}", starts[f"truck-{i}"], 100, fuel, fuel) for i in range(1, num_trucks + 1)]
    else:
        hubs, cities = range(num_hubs), range(num_nodes)
        for i in hubs:
            j = (i + 1) % num_hubs
            roads[f"hub-{i}", f"hub-{j}"] = (20, 14) if i % 2 else (20, 15)
            roads[f"hub-{j}", f"hub-{i}"] = (25, 16) if i % 2 else (20, 15)
        for i in hubs:
            # a ring with one random edge removed, plus a random chord from 4 locations on
            cut = rng.randrange(num_nodes)
            path = [f"city-{i}-{(cut + 1 + k) % num_nodes}" for k in cities]
            pairs = list(zip(path, path[1:]))
            if num_nodes >= 4:
                pairs.append(rng.choice([(a, b) for k, a in enumerate(path) for b in path[k + 2 :]]))
            pairs.append((f"hub-{i}", f"city-{i}-{rng.randrange(num_nodes)}"))
            for a, b in pairs:
                roads[a, b] = roads[b, a] = (3, 2) if a.startswith("hub") else (10, 12)
        objects += [f"hub-{i} - location" for i in hubs]
        objects += [f"truck-{j} - vehicle" for j in range(num_trucks)]
        objects += [f"ctruck-{i}-0 - vehicle" for i in hubs]
        objects += [f"city-{i}-{k} - location" for i in hubs for k in cities]
        objects += [f"package-{p} - package" for p in range(num_packages)]
        stations = [f"hub-{i}" for i in hubs]
        offset = rng.randrange(num_hubs)
        trucks = [(f"truck-{j}", f"hub-{(offset + j) % num_hubs}", 100, 0, 15 * num_hubs) for j in range(num_trucks)]
        trucks += [(f"ctruck-{i}-0", f"hub-{i}", 30, 0, 2 * (2 + 12 * (num_nodes - 1))) for i in hubs]
        middle = num_nodes // 2
        for p in range(num_packages):
            start, target = p % num_hubs, (p % num_hubs + num_hubs // 2) % num_hubs
            init.append(f"(= (package-size package-{p}) {10 if p % 2 == 0 else 20})")
            init.append(f"(at package-{p} city-{start}-{(middle + p) % num_nodes})")
            goals.append(f"(at package-{p} city-{target}-{(middle - p) % num_nodes})")
        goals += [f"(at {truck} {location})" for truck, location, *_ in trucks]

    roads_init: list[str] = []
    for (a, b), (length, demand) in roads.items():
        roads_init += [f"(road {a} {b})", f"(= (road-length {a} {b}) {length})", f"(= (fuel-demand {a} {b}) {demand})"]
    init = roads_init + init + [f"(has-petrol-station {s})" for s in stations]
    for truck, location, capacity, fuel_left, fuel_max in trucks:
        init += [f"(at {truck} {location})", f"(ready-loading {truck})", f"(= (capacity {truck}) {capacity})"]
        init += [f"(= (fuel-left {truck}) {fuel_left})", f"(= (fuel-max {truck}) {fuel_max})"]

    nl = "\n    "
    name = f"transport-{kind}-{num_nodes}nodes-{num_trucks}trucks-{num_packages}packages"
    return f"""(define (problem {name})
  (:domain transport)
  (:objects
    {nl.join(objects)}
  )
  (:init
    {nl.join(init)}
  )
  (:goal (and
    {nl.join(goals)}
  ))
  (:metric minimize (total-time))
)
""".lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal numeric Transport PDDL problem.")
    parser.add_argument("num_nodes", type=int, help="locations per city")
    parser.add_argument("num_trucks", type=int, help="trucks (hubs: hub trucks)")
    parser.add_argument("num_packages", type=int)
    parser.add_argument("-k", "--kind", choices=KINDS, default="city")
    parser.add_argument("-d", "--degree", type=int, default=3, help="target road degree (city, two-cities)")
    parser.add_argument("--num-hubs", type=int, default=3, help="hubs (hubs)")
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
