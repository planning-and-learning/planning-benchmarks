#!/usr/bin/env python3
# Reconstruction from the IPC 2004 temporal Airport tasks (Sebastian Trueg's exports of
# the Astras airport simulator): the IPC maps are real airports, so this generator
# builds a synthetic one-way taxi loop with the same kinds of segments (runways with
# start ends and side segments, taxiways, gate connectors and parking stands),
# inbound planes that must park and outbound planes that must take off.

from __future__ import annotations

import argparse
import random
import sys

VARIANTS = ("adl", "time_windows")
NORTH, SOUTH = "north", "south"


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_inbound: int,
    num_outbound: int,
    seed: int | None = None,
    variant: str = "adl",
    num_gates: int = 4,
    num_runways: int = 1,
    num_taxiways: int = 29,
    num_landings: int = 4,
) -> str:
    """Generate a temporal Airport task.

    The airport is one loop: per runway its start end ``rwR_a`` (taken off from
    facing south), main segment ``rwR`` and far end ``rwR_b``, then the runway's
    share of the ``num_taxiways`` taxiway segments ``twI`` (first half facing
    north, second half south). Gate ``G`` is a connector ``gcG`` off a taxiway
    and a stand ``gG``; four side segments per runway only appear in the
    blocking relation. Outbound planes push back from their stand and must be
    airborne from a random runway's start end; inbound planes start on a random
    free runway or taxiway segment and must park at a distinct stand (possibly
    one an outbound plane leaves). With
    ``variant="time_windows"`` a dummy landing plane blocks a random runway
    for 30 time units ``num_landings`` times.
    """
    for name, value, minimum in (
        ("num_inbound", num_inbound, 0),
        ("num_outbound", num_outbound, 0),
        ("num_gates", num_gates, 1),
        ("num_runways", num_runways, 1),
        ("num_taxiways", num_taxiways, 1),
        ("num_landings", num_landings, 1),
    ):
        if not _is_int(value) or value < minimum:
            raise ValueError(f"{name} must be an integer at least {minimum}")
    if num_inbound + num_outbound < 1:
        raise ValueError("num_inbound + num_outbound must be at least 1")
    if num_gates < max(num_inbound, num_outbound):
        raise ValueError("num_gates must be at least num_inbound and num_outbound")
    if num_taxiways < num_runways or num_taxiways < num_gates:
        raise ValueError("num_taxiways must be at least num_runways and num_gates")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")

    rng = random.Random(seed)
    # The loop with the facing of a plane on each segment; lengths drawn per segment.
    loop: list[tuple[str, str]] = []
    taxiways: list[str] = []
    length: dict[str, int] = {}
    runway_segments: list[list[str]] = []
    for r in range(1, num_runways + 1):
        ends = (f"rw{r}_a", f"rw{r}", f"rw{r}_b")
        sides = [f"rw{r}_{end}{i}" for end in "ab" for i in (1, 2)]
        runway_segments.append([*ends, *sides])
        loop += [(s, SOUTH) for s in ends]
        length[ends[0]] = length[ends[2]] = rng.randint(50, 150)
        length[ends[1]] = rng.randint(400, 1300)
        length.update((s, rng.randint(10, 100)) for s in sides)
        share = num_taxiways // num_runways + (r <= num_taxiways % num_runways)
        for i in range(share):
            name = f"tw{len(taxiways) + 1}"
            taxiways.append(name)
            loop.append((name, NORTH if i < share // 2 else SOUTH))
            length[name] = rng.randint(34, 150)
    facing = dict(loop)

    moves: list[tuple[str, str, str, str]] = []  # (from, to, facing before, facing after)
    for (s1, d1), (s2, d2) in zip(loop, loop[1:] + loop[:1]):
        moves.append((s1, s2, d1, d2))
    gate_taxiway: dict[int, str] = {}
    for g in range(1, num_gates + 1):
        t = taxiways[(g - 1) * len(taxiways) // num_gates]
        gate_taxiway[g] = t
        moves += [(t, f"gc{g}", facing[t], SOUTH), (f"gc{g}", f"g{g}", SOUTH, SOUTH)]
        length[f"gc{g}"] = rng.randint(40, 100)
        length[f"g{g}"] = rng.randint(60, 100)
    pushbacks = {
        g: [(f"g{g}", f"gc{g}", SOUTH, SOUTH), (f"gc{g}", t, SOUTH, facing[t])] for g, t in gate_taxiway.items()
    }

    # A plane on s facing d also blocks the segment it came from; on a runway the
    # whole runway with its side segments.
    is_blocked: set[tuple[str, str, str]] = set()
    for s1, s2, _, d2 in moves + [m for edges in pushbacks.values() for m in edges]:
        is_blocked.add((s1, s2, d2))
    for segments in runway_segments:
        for s in segments[:3]:
            is_blocked.update((other, s, facing[s]) for other in segments if other != s)

    def blocks(s: str, d: str) -> set[str]:
        return {s} | {x for x, y, e in is_blocked if (y, e) == (s, d)}

    outbound_gates = rng.sample(range(1, num_gates + 1), num_outbound)
    inbound_goals = rng.sample(range(1, num_gates + 1), num_inbound)
    taken: set[str] = set()
    for g in outbound_gates:
        taken |= blocks(f"g{g}", SOUTH)
    candidates = [s for s, _ in loop if not s.endswith(("_a", "_b"))]
    rng.shuffle(candidates)
    inbound_starts: list[str] = []
    for s in candidates:
        if len(inbound_starts) < num_inbound and not blocks(s, facing[s]) & taken:
            inbound_starts.append(s)
            taken |= blocks(s, facing[s])
    if len(inbound_starts) < num_inbound:
        raise ValueError("too many inbound planes for the taxiways")

    planes: list[tuple[str, str, str, str]] = []  # (name, segment, facing, goal)
    for i, s in enumerate(inbound_starts, 1):
        planes.append((f"airplane_in{i}", s, facing[s], f"(is-parked airplane_in{i} g{inbound_goals[i - 1]})"))
    for i, g in enumerate(outbound_gates, 1):
        runway = rng.randint(1, num_runways)
        planes.append((f"airplane_out{i}", f"g{g}", SOUTH, f"(airborne airplane_out{i} rw{runway}_a)"))

    init: list[str] = []
    for name, s, d, _ in planes:
        init += [f"(at-segment {name} {s})", f"(facing {name} {d})", f"(has-type {name} medium)"]
        init += [f"(blocked {x} {name})" for x in sorted(blocks(s, d))] + [f"(occupied {s})"]
        init.append(f"(is-moving {name})" if name.startswith("airplane_in") else f"(is-pushing {name})")
        init.append(f"(= (engines {name}) 2)")
    init += [f"(can-move {s1} {s2} {d1})" for s1, s2, d1, _ in moves]
    init += [f"(move-dir {s1} {s2} {d2})" for s1, s2, _, d2 in moves]
    for g in outbound_gates:
        init += [f"(can-pushback {s1} {s2} {d1})" for s1, s2, d1, _ in pushbacks[g]]
        init += [f"(move-back-dir {s1} {s2} {d2})" for s1, s2, _, d2 in pushbacks[g]]
    init += [f"(is-blocked {x} medium {s} {d})" for x, s, d in sorted(is_blocked)]
    for r in range(1, num_runways + 1):
        init += [f"(is-start-runway rw{r}_a {SOUTH})", f"(is-start-runway rw{r}_b {NORTH})"]
    init += [f"(= (length {s}) {n})" for s, n in length.items()]
    objects = [name for name, *_ in planes]
    if variant == "time_windows":
        objects.append("dummy_landing_airplane")
        start = rng.randint(5, 250)
        for _ in range(num_landings):
            for s in runway_segments[rng.randrange(num_runways)]:
                init += [
                    f"(at {start} (blocked {s} dummy_landing_airplane))",
                    f"(at {start + 30} (not (blocked {s} dummy_landing_airplane)))",
                ]
            start += rng.choice((60, 120, 180, 240, 330))

    nl = "\n\t"
    return (f"""(define (problem airport-{num_inbound}-{num_outbound}-{len(length)})
(:domain airport_durative)
(:objects
\t{" ".join(objects)} - airplane
\tmedium - airplanetype
\tnorth south - direction
\t{" ".join(length)} - segment
)
(:init
\t{nl.join(init)}
)
(:goal (and
\t{nl.join(goal for *_, goal in planes)}
))
(:metric minimize (total-time))
)
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Airport PDDL problem.")
    parser.add_argument("-i", "--num-inbound", type=int, required=True)
    parser.add_argument("-o", "--num-outbound", type=int, required=True)
    parser.add_argument("-s", "--seed", type=int)
    parser.add_argument("-v", "--variant", choices=VARIANTS, default="adl")
    parser.add_argument("-g", "--num-gates", type=int, default=4)
    parser.add_argument("-r", "--num-runways", type=int, default=1)
    parser.add_argument("-t", "--num-taxiways", type=int, default=29)
    parser.add_argument("-l", "--num-landings", type=int, default=4, help="landing windows (time_windows only)")
    args = parser.parse_args(argv)
    try:
        problem = make_problem(**vars(args))
    except ValueError as error:
        parser.error(str(error))
    print(problem, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
