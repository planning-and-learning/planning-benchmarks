#!/usr/bin/env python3
# Port of pddl-generators satellite/satgen.cc in its temporal modes, the generator of
# the IPC 2002 temporal tasks: the typed STRIPS task of classical/ipc/satellite (same
# pre-2021 satgen) plus the total-time metric (`satgen -s`, simple_time; IPC 2014 reuses
# its domain) and, for `satgen -t` (time; IPC 2004 time_ipc2004 reuses those tasks),
# slew and calibration times. The IPC 2004 time-window variants (antenna or send-window
# TILs, send times, complex: `satgen -c` data plus image utilities) were made by hand
# from planner runs with no published generator; they are reconstructed from the tasks.

from __future__ import annotations

import argparse
import random
import re
import sys
from decimal import Decimal

from pypddl_datasets.generators.classical.ipc.satellite.generator import make_problem as make_strips_problem

VARIANTS = ("time", "simple_time", "time_ipc2004", "time_windows", "complex_time_windows")
WINDOW = 80.04  # length of every IPC 2004 visibility window
IMAGES_PER_WINDOW = 4


def _number(value: float, digits: int) -> str:
    # satgen prints with C++ precision `digits` (%g); spelled out without an exponent
    return format(Decimal(f"{value:.{digits}g}"), "f")


def make_problem(
    num_satellites: int,
    max_instruments: int,
    num_modes: int,
    num_targets: int,
    num_observations: int,
    seed: int | None = None,
    variant: str = "time",
) -> str:
    """Generate a temporal Satellite task.

    The symbolic task is satgen's (classical/ipc/satellite, typed); every variant
    minimises ``total-time`` except ``complex_time_windows``. Time variants add
    ``slew_time`` |a-b| (a, b uniform in [0, 100)) for every pair of directions and a
    ``calibration_time`` uniform in [0, 100) per calibration target. Time windows:
    each image goal becomes ``sent_image`` with a send time uniform in [5, 20); the
    images are taken by a capable satellite (start 20..60, then 4..16 per image) and
    grouped by time into windows of 4, each open for 80.04 from its last image on to
    the satellites that took them; ``time_windows`` serves the windows by antennas
    (greedy reuse), ``complex_time_windows`` by one send window each and adds satgen
    ``-c`` data (capacity 1000, sizes 1..min(300, 4000/O)), image utilities per window
    (constant, falling by 30/W per window, or random in [10, 40)) and the metric
    ``a * total-time - b * overall-image-utility``.
    """
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")
    strips = make_strips_problem(
        num_satellites, max_instruments, num_modes, num_targets, num_observations, seed=seed, typed=True
    )
    head, goal = strips.split("  )\n  (:goal", 1)
    objects, init = head.split("  )\n  (:init", 1)
    metric = "(:metric minimize (total-time))"
    if variant == "simple_time":
        return f"{head}  )\n  (:goal{goal[:-2]}  {metric}\n)\n"

    rng = random.Random(None if seed is None else f"satellite-time-{seed}")
    directions = re.findall(r"(\S+) - direction", objects)
    facts: list[str] = []
    for instrument, target in re.findall(r"\(calibration_target (\S+) (\S+)\)", init):
        facts.append(f"(= (calibration_time {instrument} {target}) {_number(100 * rng.random(), 3)})")
    for j, later in enumerate(directions):
        for earlier in directions[:j]:
            slew = _number(abs(100 * rng.random() - 100 * rng.random()), 4)
            facts += [f"(= (slew_time {later} {earlier}) {slew})", f"(= (slew_time {earlier} {later}) {slew})"]

    if variant in ("time_windows", "complex_time_windows"):
        satellites = re.findall(r"(\S+) - satellite", objects)
        host = dict(re.findall(r"\(on_board (\S+) (\S+)\)", init))
        capable: dict[str, set[str]] = {}
        for instrument, mode in re.findall(r"\(supports (\S+) (\S+)\)", init):
            capable.setdefault(mode, set()).add(host[instrument])
        images: list[tuple[str, str]] = re.findall(r"\(have_image (\S+) (\S+)\)", goal)
        goal = goal.replace("(have_image ", "(sent_image ")
        facts += [f"(= (send_time {d} {m}) {5 + 15 * rng.random():.2f})" for d, m in images]
        # ponytail: a planner-free stand-in for the IPC's plan-derived windows
        clock = {s: 20 + 40 * rng.random() for s in satellites}
        taken: list[tuple[float, str]] = []
        for _, mode in images:
            satellite = rng.choice(sorted(capable.get(mode, satellites)))
            clock[satellite] += 4 + 12 * rng.random()
            taken.append((clock[satellite], satellite))
        taken.sort()
        windows = [taken[k : k + IMAGES_PER_WINDOW] for k in range(0, len(taken), IMAGES_PER_WINDOW)]
        opens = [float(round(chunk[-1][0])) for chunk in windows]
        if variant == "time_windows":
            ends: list[float] = []  # per antenna, when its last window closes
            owners: list[str] = []
            for start in opens:
                free = next((a for a, end in enumerate(ends) if end <= start), len(ends))
                if free == len(ends):
                    ends.append(0)
                ends[free] = start + WINDOW
                owners.append(f"antenna{free}")
            names, kind, predicate = sorted(set(owners), key=lambda a: int(a[7:])), "antenna", "visible"
        else:
            owners = names = [f"window{k}" for k in range(len(windows))]
            kind, predicate = "sendwindow", "active"
            capacity = min(300, 4000 // num_observations)
            modes = re.findall(r"(\S+) - mode", objects)
            facts += [f"(= (data_capacity {s}) 1000)" for s in satellites]
            observations = directions[num_targets:]
            facts += [f"(= (data {d} {m}) {1 + rng.randrange(capacity)})" for m in modes for d in observations]
            facts += ["(= (data-stored) 0)", "(= (overall-image-utility) 0)"]
            for d, m in images:
                shape, base = rng.random(), 10 + 30 * rng.random()
                for k, window in enumerate(names):
                    if shape < 0.33:
                        utility = base
                    elif shape < 0.41:  # falling profiles start in [30, 40)
                        utility = 30 + (base - 10) / 3 - 30 * k / len(names)
                    else:
                        utility = 10 + 30 * rng.random()
                    facts.append(f"(= (image-utility {d} {m} {window}) {utility:.2f})")
            time_weight = max(1, len(images) * (1 + rng.randrange(10)) // 2)
            utility_weight = 1 + rng.randrange(10)
            metric = (
                f"(:metric minimize (- (* {time_weight} (total-time)) (* {utility_weight} (overall-image-utility))))"
            )
        objects += "".join(f"    {name} - {kind}\n" for name in names)
        for start, owner, chunk in zip(opens, owners, windows):
            for satellite in sorted({s for _, s in chunk}, key=lambda s: int(s[9:])):
                facts.append(f"(at {start:.2f} ({predicate} {owner} {satellite}))")
                facts.append(f"(at {start + WINDOW:.2f} (not ({predicate} {owner} {satellite})))")
        facts += [f"(available {name})" for name in names]

    init += "".join(f"    {fact}\n" for fact in facts)
    return f"{objects}  )\n  (:init{init}  )\n  (:goal{goal[:-2]}  {metric}\n)\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Satellite PDDL problem.")
    parser.add_argument("--num-satellites", type=int, required=True)
    parser.add_argument("--max-instruments", type=int, default=3, help="maximum instruments per satellite")
    parser.add_argument("--num-modes", type=int, required=True)
    parser.add_argument("--num-targets", type=int, required=True)
    parser.add_argument("--num-observations", type=int, required=True)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--variant", choices=VARIANTS, default="time")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
