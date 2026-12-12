#!/usr/bin/env python3
# Port of pddl-generators trucks/trucks.c (gen-Trucks, Yannis Dimopoulos, Alfonso Gerevini and
# Alessandro Saetti) in its IPC 2006 temporal modes, commented out upstream: `-time` (Trucks Time),
# `-constraint` (Trucks TimeConstraints) and `-timetil` (Trucks Time-TIL).

from __future__ import annotations

import argparse
import math
import random
import sys

VARIANTS = ("time", "constraints", "til")
DOMAINS = {"time": "trucks-time", "constraints": "trucks-constraints", "til": "trucks-timetil"}


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_trucks: int,
    num_locations: int,
    num_packages: int,
    num_areas: int,
    seed: int | None = None,
    variant: str = "time",
) -> str:
    """Generate a temporal Trucks task.

    As upstream: trucks at uniform locations, packages in groups of ``num_areas`` at
    a uniform location, locations completely connected with the Euclidean distance
    of uniform points in [0, 1000)^2 as drive time, every package to a uniform other
    location. With probability 1 - 1/num_areas a package has a deadline: the 1.1-fold
    drive time of upstream's estimated delivery tour (trucks serve the groups in
    turn). ``time`` ignores deadlines; ``constraints`` turns them into ``within``
    constraints (the other packages stay goals); ``til`` into a ``deliverable`` fact
    that a timed initial literal deletes at the deadline (the others only need
    ``at-destination``).
    """
    for label, value, minimum in (
        ("num_trucks", num_trucks, 1),
        ("num_locations", num_locations, 2),
        ("num_packages", num_packages, 1),
        ("num_areas", num_areas, 1),
    ):
        if not _is_int(value) or value < minimum:
            raise ValueError(f"{label} must be an integer at least {minimum}")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")

    rng = random.Random(seed)
    trucks = [rng.randrange(num_locations) for _ in range(num_trucks)]
    starts: list[int] = []
    while len(starts) < num_packages:
        location = rng.randrange(num_locations)
        starts += [location] * min(num_areas, num_packages - len(starts))
    xs = [rng.randrange(1000) for _ in range(num_locations)]
    ys = [rng.randrange(1000) for _ in range(num_locations)]
    finals: list[int] = []
    for start in starts:
        final = start
        while final == start:
            final = rng.randrange(num_locations)
        finals.append(final)
    deadline = [rng.randrange(num_areas) != 0 for _ in starts]

    def drive(a: int, b: int) -> float:
        return math.hypot(xs[a] - xs[b], ys[a] - ys[b])

    # Upstream's deadlines: wave w (packages w*A .. w*A+A-1) is served by truck w mod T,
    # which drives from its location or its last drop-off to the wave's pickup, then
    # along the drop-offs; every deadline package of the wave gets the tour time so far.
    tour = [0.0] * num_trucks
    within: dict[int, float] = {}
    for wave in range(-(-num_packages // num_areas)):
        first = wave * num_areas
        last = min(first + num_areas, num_packages) - 1
        truck = wave % num_trucks
        if wave < num_trucks:
            tour[truck] = drive(trucks[wave], starts[first]) * 1.1
        else:
            tour[truck] += drive(finals[first - num_trucks * num_areas + num_areas - 1], starts[first]) * 1.1
        tour[truck] += drive(starts[first], finals[first]) * 1.1
        tour[truck] += sum(drive(finals[i], finals[i + 1]) * 1.1 for i in range(first, last))
        within.update((i, tour[truck]) for i in range(first, last + 1) if deadline[i])

    init = [f"(at truck{t + 1} l{loc + 1})" for t, loc in enumerate(trucks)]
    init += [f"(free a{a} truck{t})" for t in range(1, num_trucks + 1) for a in range(1, num_areas + 1)]
    init += [f"(closer a{i} a{j})" for i in range(1, num_areas + 1) for j in range(i + 1, num_areas + 1)]
    init += [f"(at package{p + 1} l{loc + 1})" for p, loc in enumerate(starts)]
    init += [f"(connected l{i + 1} l{j + 1})" for i in range(num_locations) for j in range(num_locations) if i != j]
    if variant == "til":
        init += [f"(deliverable package{p + 1} l{finals[p] + 1})" for p in within]
        init += [f"(at {t:.1f} (not (deliverable package{p + 1} l{finals[p] + 1})))" for p, t in within.items()]
    init += [
        f"(= (drive-time l{i + 1} l{j + 1}) {drive(i, j):.1f})"
        for i in range(num_locations)
        for j in range(num_locations)
        if i != j
    ]

    goals: list[str] = []
    constraints = ""
    for p, final in enumerate(finals):
        delivered = f"(delivered package{p + 1} l{final + 1})"
        if variant == "constraints" and p in within:
            constraints += f"\n\t(within {within[p]:.1f} {delivered})"
        elif variant == "til" and p not in within:
            goals.append(f"(at-destination package{p + 1} l{final + 1})")
        else:
            goals.append(delivered)
    requirements = ""
    if constraints:
        requirements = "  (:requirements :constraints)\n"
        constraints = f"(:constraints (and{constraints}))\n\n"

    objects = [
        *(f"truck{i} - truck" for i in range(1, num_trucks + 1)),
        *(f"package{i} - package" for i in range(1, num_packages + 1)),
        *(f"l{i} - location" for i in range(1, num_locations + 1)),
        *(f"a{i} - truckarea" for i in range(1, num_areas + 1)),
    ]
    nl = "\n\t"
    return f"""(define (problem truck-t{num_trucks}-l{num_locations}-p{num_packages}-a{num_areas})
(:domain {DOMAINS[variant]})
{requirements}(:objects
\t{nl.join(objects)})

(:init
\t{nl.join(init)})

(:goal (and
\t{nl.join(goals)}))

{constraints}(:metric minimize (total-time))
)
""".lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Trucks PDDL problem.")
    parser.add_argument("-t", "--num-trucks", type=int, required=True)
    parser.add_argument("-l", "--num-locations", type=int, required=True)
    parser.add_argument("-p", "--num-packages", type=int, required=True)
    parser.add_argument("-a", "--num-areas", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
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
