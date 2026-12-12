#!/usr/bin/env python3
# Port of pddl-generators woodworking/temporal/create_woodworking_instance.py, the
# generator of the IPC 2008 temporal tasks (sawing, painting and general tasks;
# part sizes 5..15 are action durations). Python 2 rounding as in 2008; sets are
# iterated in sorted order so a seed gives one task.

from __future__ import annotations

import argparse
import math
import random
import sys

TASK_TYPES = ("general", "sawing", "painting")
COLOURS = ["black", "white", "red", "green", "blue", "mauve"]
WOODS = ["oak", "pine", "cherry", "teak", "mahogany", "beech", "walnut"]
MACHINES = ["highspeed-saw", "glazer", "grinder", "immersion-varnisher", "planer", "saw", "spray-varnisher"]
PROPS = ["treatment", "surface-condition", "colour", "wood"]


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _round(value: float) -> int:
    return int(math.floor(value + 0.5))  # Python 2 round, as the 2008 generator ran


def make_problem(num_parts: int, seed: int | None = None, task_type: str = "general") -> str:
    """Generate a temporal Woodworking task.

    ``task_type`` (10 IPC tasks each):
    - ``sawing``: only ``parts // 5 + 1`` highspeed saws and one saw; every part is
      unused and gets a wood goal with probability 1/2; boards hold exactly the wood.
    - ``painting``: one of each machine plus ``ceil(N(0.3 * parts, 1))`` extra
      painters; every part gets a colour goal (never natural).
    - ``general``: one of each machine plus ``ceil(N(0.4 * parts, 1))`` extra machines
      of uniform kind; 2, 2, 2, 3 or 4 random goal properties per part.
    Outside sawing, a part is available with probability 1/5 (with a random finish not
    meeting its goal) and boards hold 1.2 times the wood. Part sizes are uniform 5..15;
    unused parts of a wood are packed four to a board.
    """
    if not _is_int(num_parts) or num_parts < 1:
        raise ValueError("num_parts must be an integer at least 1")
    if task_type not in TASK_TYPES:
        raise ValueError(f"task_type must be one of {', '.join(TASK_TYPES)}")
    rng = random.Random(seed)

    machines = dict.fromkeys(MACHINES, 1)
    if task_type == "sawing":
        machines = dict.fromkeys(MACHINES, 0)
        machines.update({"highspeed-saw": num_parts // 5 + 1, "saw": 1})
    elif task_type == "painting":
        for _ in range(math.ceil(rng.normalvariate(0.3 * num_parts, 1))):
            machines[rng.choice(["spray-varnisher", "glazer", "glazer", "immersion-varnisher"])] += 1
    else:
        for _ in range(math.ceil(rng.normalvariate(0.4 * num_parts, 1))):
            machines[rng.choice(MACHINES)] += 1

    colours = COLOURS[: max(_round(0.7 * num_parts), 2)]
    woods = rng.sample(WOODS, max(_round(0.25 * num_parts), 2))

    def goal_selection() -> list[str]:
        if task_type == "sawing":
            return ["wood"] if rng.choice([0, 1]) else []
        if task_type == "painting":
            return ["colour"]
        return rng.sample(PROPS, rng.choice([2, 2, 2, 3, 4]))

    parts: list[tuple[dict[str, str], list[str], dict[str, str], int]] = []
    for _ in range(num_parts):
        goal = {
            "treatment": rng.choice(["varnished", "glazed"]),
            "surface-condition": rng.choice(["smooth", "verysmooth"]),
            "colour": rng.choice(colours if task_type == "painting" else [*colours, "natural"]),
            "wood": rng.choice(woods),
        }
        selection = goal_selection()
        init: dict[str, str] = {}
        if task_type != "sawing" and rng.choice(["unused"] * 4 + ["available"]) == "available":
            while True:
                init = {
                    "treatment": rng.choice(["varnished", "glazed", "colourfragments"]),
                    "surface-condition": rng.choice(["rough", "smooth", "verysmooth"]),
                    "wood": goal["wood"],
                    "colour": rng.choice(sorted({*colours, "natural"} - {goal["colour"]})),
                }
                if any(init[prop] != goal[prop] for prop in selection):
                    break
                selection = rng.sample(PROPS, len(selection))  # upstream: same number of goals, redrawn
        parts.append((goal, selection, init, rng.randint(5, 15)))

    quantities: dict[str, list[int]] = {}
    for goal, _, init, size in parts:
        if not init:
            quantities.setdefault(goal["wood"], []).append(size)
    factor = 1.0 if task_type == "sawing" else 1.2
    boards: list[tuple[str, int, str]] = []
    for wood, sizes in quantities.items():
        rng.shuffle(sizes)
        for start in range(0, len(sizes), 4):
            size = math.ceil(sum(sizes[start : start + 4]) * factor)
            boards.append((wood, size, rng.choice(["rough"] * 3 + ["smooth"])))

    names = {kind: [f"{kind}{i}" for i in range(n)] for kind, n in machines.items() if n}
    has_colour: dict[str, set[str]] = {m: set() for kind in ("spray-varnisher", "immersion-varnisher", "glazer")
                                       for m in names.get(kind, [])}
    necessary: dict[str, set[str]] = {"varnished": set(), "glazed": set(), "unspecified": set()}
    for goal, selection, _, _ in parts:
        if "colour" in selection:
            necessary[goal["treatment"] if "treatment" in selection else "unspecified"].add(goal["colour"])

    def pick(kind: str, share: float) -> list[str]:
        pool = names.get(kind, [])
        return rng.sample(pool, math.ceil(share * len(pool)))

    for colour in sorted(necessary["varnished"]):
        for machine in pick("spray-varnisher", 0.6) + pick("immersion-varnisher", 0.6):
            has_colour[machine].add(colour)
    for colour in sorted(necessary["glazed"]):
        for machine in pick("glazer", 0.6):
            has_colour[machine].add(colour)
    for colour in sorted(necessary["unspecified"]):
        for machine in pick("spray-varnisher", 0.3) + pick("immersion-varnisher", 0.3) + pick("glazer", 0.3):
            has_colour[machine].add(colour)
    for machine, owned in has_colour.items():
        if not owned:
            owned.add(rng.choice(colours))

    kind_text = "" if task_type == "general" else f"{task_type} "
    lines = [f"; woodworking {kind_text}task with {num_parts} parts", "; Machines:"]
    lines += [f";   {len(ms)} {kind}" for kind, ms in names.items()]
    lines += ["", "(define (problem wood-prob)", "  (:domain woodworking)", "  (:objects"]
    lines += [f"    {' '.join(ms)} - {kind}" for kind, ms in names.items()]
    lines += [f"    {' '.join(colours)} - acolour", f"    {' '.join(woods)} - awood"]
    lines += [f"    {' '.join(f'p{i}' for i in range(num_parts))} - part"]
    if boards:  # upstream prints an empty board list when every part is available
        lines.append(f"    {' '.join(f'b{i}' for i in range(len(boards)))} - board")
    lines += ["  )", "  (:init"]
    if task_type != "sawing":
        lines += [
            "    (grind-treatment-change varnished colourfragments)",
            "    (grind-treatment-change glazed untreated)",
            "    (grind-treatment-change untreated untreated)",
            "    (grind-treatment-change colourfragments untreated)",
            "    (is-smooth smooth)",
            "    (is-smooth verysmooth)",
        ]
    for kind, ms in names.items():
        for machine in ms:
            lines.append(f"    (idle {machine})")
            if kind == "highspeed-saw":
                lines.append(f"    (empty {machine})")
            lines += [f"    (has-colour {machine} {colour})" for colour in sorted(has_colour.get(machine, ()))]
    for i, (_, _, init, size) in enumerate(parts):
        if init:
            lines += [f"    (available p{i})", *(f"    ({prop} p{i} {value})" for prop, value in init.items())]
        else:
            lines.append(f"    (unused p{i})")
        lines.append(f"    (= (goal-size p{i}) {size})")
    for i, (wood, size, surface) in enumerate(boards):
        lines += [f"    (= (board-size b{i}) {size})", f"    (wood b{i} {wood})"]
        lines += [f"    (surface-condition b{i} {surface})", f"    (available b{i})"]
    lines += ["  )", "  (:goal", "    (and"]
    for i, (goal, selection, _, _) in enumerate(parts):
        lines += [f"      (available p{i})", *(f"      ({prop} p{i} {goal[prop]})" for prop in selection)]
    lines += ["    )", "  )", "  (:metric minimize (total-time))", ")"]
    return ("\n".join(lines) + "\n").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Woodworking PDDL problem.")
    parser.add_argument("-p", "--num-parts", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-t", "--task-type", choices=TASK_TYPES, default="general")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
