#!/usr/bin/env python3
# Reconstruction from the IPC 2004 temporal UMTS tasks (Roman Englert, December 2003):
# no generator was published. Every task configures the same ten applications on
# mobile m1; values are drawn from the per-application ranges seen in the 50 + 1
# tasks of each set, and the goal asks for the bearer service of the first k apps.

from __future__ import annotations

import argparse
import random
import sys

VARIANTS = ("time", "time_windows", "flaw", "flaw_time_windows")
NUM_APPLICATIONS = 10
MODULES = ("trm", "ct", "am", "aeem", "rrc", "rab", "aeei", "bs")
# Lowest duration per module (time-trm .. time-bs); each value is lowest + 0..19.
SHORT_TIMES = (51, 41, 31, 61, 171, 61, 71, 11)
LONG_TIMES = (61, 41, 61, 61, 201, 61, 31, 21)  # applications 1 and 6
# (lowest, number of values) of app-cpu, app-display, app-energy and list-pdu.
GAME = ((71, 20), (31, 20), (11, 20), (119, 20))  # application 1
TICKER = ((1, 20), (1, 20), (11, 20), (55, 20))  # application 2
OTHER = ((1, 20), (1, 15), (1, 15), (247, 20))  # applications 3..8
LIMITS = (
    ("max-mobile-cpu", 300),
    ("max-d-available", 140),
    ("max-k-available", 12),
    ("max-e-load", 150),
    ("max-mobile-channels-available", 12),
    ("max-num-mobiles", 256),
    ("max-num-calls", 10),
    ("max-mobile-storage", 2000),
    ("max-logical-channels", 100),
    ("max-cell-update", 10),
    ("max-handover", 10),
    ("max-active-set-up", 10),
    ("max-ggsn-bitrate", 10000),
    ("max-no-pdp", 20),
    ("max-no-apn", 20),
)
USAGE = (
    "has-mobile-cpu",
    "has-d-available",
    "has-k-available",
    "has-e-load",
    "has-mobile-channels-available",
    "has-num-mobiles",
    "has-num-calls",
    "has-mobile-storage",
    "has-logical-channels",
    "has-cell-update",
    "has-handover",
    "has-active-set-up",
    "has-ggsn-bitrate",
    "has-max-no-pdp",
    "has-max-no-apn",
)


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _small(rng: random.Random) -> int:
    """Keyboard and channel needs: 1 in about half the IPC values, otherwise 1..11."""
    return 1 if rng.random() < 0.5 else rng.randint(1, 11)


def make_problem(num_goals: int, seed: int | None = None, variant: str = "time") -> str:
    """Generate a temporal UMTS task whose goal is ``bs-ok`` for applications 1..num_goals.

    Module durations, resource needs and list PDU sizes are uniform over a window
    of 15 or 20 values per application (constants above); keyboard and channel
    needs are 1 with probability 0.5, else uniform in 1..11; applications 9 and 10
    always have the fixed needs of the IPC tasks. The ``time_windows`` variants
    replace the static ``begin-init``/``begin-aeei`` facts by timed initial
    literals, with the wider windows of the IPC tasks with ten goals. The
    ``flaw`` variants use the domain with the extra FLAW action.
    """
    if not _is_int(num_goals) or not 1 <= num_goals <= NUM_APPLICATIONS:
        raise ValueError(f"num_goals must be an integer between 1 and {NUM_APPLICATIONS}")
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {', '.join(VARIANTS)}")

    rng = random.Random(seed)
    apps = range(1, NUM_APPLICATIONS + 1)
    init: list[str] = []
    for a in apps:
        times = LONG_TIMES if a in (1, 6) else SHORT_TIMES
        for module, lowest in zip(MODULES, times):
            if a == 2 and module == "aeem":
                lowest = 51
            init.append(f"(= (time-{module} a{a}) {lowest + rng.randrange(20)})")
    for a in apps:
        init += [f"(location m{a})", f"(authentification m{a})"]
    for a in apps:
        if a >= 9:
            cpu, display, keyboard, energy, channels, pdu = 10, 5, 1, 10 if a == 9 else 5, 1, 256
        else:
            base = GAME if a == 1 else TICKER if a == 2 else OTHER
            cpu, display, energy, pdu = (lowest + rng.randrange(width) for lowest, width in base)
            keyboard, channels = _small(rng), _small(rng)
        init += [
            f"(initiated a{a} m1)",
            f"(qos-params a{a} l{a})",
            f"(= (list-pdu l{a}) {pdu})",
            f"(= (app-cpu a{a} m1) {cpu})",
            f"(= (app-display a{a} m1) {display})",
            f"(= (app-keyboard a{a} m1) {keyboard})",
            f"(= (app-energy a{a} m1) {energy})",
            f"(= (app-channels a{a} m1) {channels})",
        ]
        if a == 1:
            init.append("(message-trm m1 ms1)")
        init.append(f"(message-aeei a{a} ms2)")
    init += [f"(= ({name}) {value})" for name, value in LIMITS]
    init += [f"(= ({name}) 0)" for name in USAGE]
    requirements = ""
    if variant.endswith("time_windows"):
        requirements = "\n(:requirements :timed-initial-literals)"
        end_init, start_aeei, end_aeei = (861, 1630, 2351) if num_goals == NUM_APPLICATIONS else (761, 1430, 2151)
        init += [
            "(at 70 (begin-init ae))",
            f"(at {end_init} (not (begin-init ae)))",
            f"(at {start_aeei} (begin-aeei ae))",
            f"(at {end_aeei} (not (begin-aeei ae)))",
        ]
    else:
        init += ["(begin-init ae)", "(begin-aeei ae)"]

    names = " ".join
    nl = "\n\t"
    return (f"""(define (problem bs)
(:domain incompatibel-application-configuration){requirements}
(:objects
\tms1 ms2 - message
\t{names(f"a{a}" for a in apps)} - application
\t{names(f"m{a}" for a in apps)} - mobile
\t{names(f"l{a}" for a in apps)} - list
\tae - agent
)
(:init
\t{nl.join(init)}
)
(:goal (and
\t{nl.join(f"(bs-ok a{a} m1 l{a} ae)" for a in range(1, num_goals + 1))}
))
(:metric minimize (total-time))
)
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal UMTS PDDL problem.")
    parser.add_argument("-g", "--num-goals", type=int, required=True)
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
