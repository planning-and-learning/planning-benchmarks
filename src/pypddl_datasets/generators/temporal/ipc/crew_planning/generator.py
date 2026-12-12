#!/usr/bin/env python3
# Port of pddl-generators crewplanning/output.ml (Minh Do), the generator of the
# IPC 2008 tasks (IPC 2011 reuses 20 of them), with the corrections of
# IBM-Labs/generalized-temporal-planning-benchmark crew-planning/generator.py (MIT)
# that make it match the IPC files: the extra day d<days+1>, the current domain's
# predicates, (available c) in the initial state and payload counts summed over
# days 1..i only.

from __future__ import annotations

import argparse
import random
import sys

FREE_MINUTES = 525  # 1440 minus the 915-minute daily routine
RPCM_PROBABILITY = 0.25  # upstream 0.5; the IPC tasks have an RPCM job on 9 of 34 days


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(num_crew: int, num_days: int, utilization: int, seed: int | None = None) -> str:
    """Generate a temporal Crew Planning task.

    Per day: the medical conference of crew member 1 with probability 1/2, of
    member j > 1 surely if member j-1 has none that day, else with probability 1/2;
    a filter change with probability 1/2; an RPCM job with probability 1/4. The
    payload activities of day d are ``trunc(T_d * utilization / 6000)``, T_d the
    minutes left until the end of day d (525 per crew member and day minus the
    other tasks and earlier payload activities). Exercise equipment: 1..num_crew.
    """
    for name, value in (("num_crew", num_crew), ("num_days", num_days), ("utilization", utilization)):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")

    rng = random.Random(seed)
    days = range(1, num_days + 1)
    crew = range(1, num_crew + 1)
    num_equipment = rng.randint(1, num_crew)
    mcs: dict[tuple[int, int], bool] = {}
    for day in days:
        for member in crew:
            mcs[day, member] = member > 1 and not mcs[day, member - 1] or rng.random() < 0.5
    rpcm = {day: rng.random() < RPCM_PROBABILITY for day in days}
    filters = {day: rng.random() < 0.5 for day in days}
    payload: dict[int, int] = {}
    for day in days:
        left = sum(
            FREE_MINUTES * num_crew
            - 60 * sum(mcs[i, member] for member in crew)
            - 420 * rpcm[i]
            - 60 * filters[i]
            - (60 * payload[i] if i < day else 0)
            for i in range(1, day + 1)
        )
        payload[day] = max(0, left * utilization // 6000)

    rpcms = [f"rpcm{day}" for day in days if rpcm[day]]
    activities = [(f"pa{day}_{k}", day) for day in days for k in range(1, payload[day] + 1)]
    objects = [
        " ".join(f"d{day}" for day in range(num_days + 2)) + " - day",
        " ".join(f"c{member}" for member in crew) + " - crewmember",
        " ".join(f"mcs{member}" for member in crew) + " - medicalstate",
        "spaceshipfilter - filterstate",
    ]
    if rpcms:
        objects.append(" ".join(rpcms) + " - rpcm")
    if activities:
        objects.append(" ".join(pa for pa, _ in activities) + " - payloadact")
    objects.append(" ".join(f"e{k}" for k in range(1, num_equipment + 1)) + " - exerequipment")

    init: list[str] = []
    for member in crew:
        init += [f"(currentday c{member} d0)", f"(done_sleep c{member} d0)", f"(available c{member})"]
    init.append("(initiated d1)")
    init += [f"(next d{day} d{day + 1})" for day in range(num_days + 1)]
    init += [f"(unused e{k})" for k in range(1, num_equipment + 1)]

    goals = [f"(done_sleep c{member} d{day})" for member in crew for day in days]
    goals.append(f"(initiated d{num_days + 1})")
    goals += [f"(mcs_finished mcs{member} d{day})" for day in days for member in crew if mcs[day, member]]
    goals += [f"(changed spaceshipfilter d{day})" for day in days if filters[day]]
    goals += [f"(done_rpcm rpcm{day} d{day})" for day in days if rpcm[day]]
    goals += [f"(payload_act_completed {pa} d{day})" for pa, day in activities]

    nl = "\n    "
    return f"""(define (problem crewplanning_{num_crew}crew_{num_days}day_{utilization}utilization)
  (:domain crewplanning)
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
    parser = argparse.ArgumentParser(description="Generate a temporal Crew Planning PDDL problem.")
    parser.add_argument("-c", "--num-crew", type=int, required=True)
    parser.add_argument("-d", "--num-days", type=int, required=True)
    parser.add_argument("-u", "--utilization", type=int, required=True, help="percent (IPC: 40, 60, 80, 100)")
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
