#!/usr/bin/env python3
# Reconstructed from the IPC 2014 temporal Road Traffic Accident Management tasks (no
# generator was published). All tasks share one map of eight towns around Huddersfield
# with fixed stations and routes; route lengths, accident towns, victims, cars and their
# states are drawn at random, vehicles are spread round-robin over their stations.

from __future__ import annotations

import argparse
import random
import sys

CITIES = ("ainley_top", "huddersfield", "halifax", "bradley", "greetland", "brighouse", "baliff_bridge", "queensbury")
# the towns accidents happen in: no IPC task has one in huddersfield or brighouse
ACCIDENT_CITIES = ("ainley_top", "halifax", "bradley", "greetland", "baliff_bridge", "queensbury")
ROUTES = (
    ("hud_bradley", "huddersfield", "bradley"),
    ("bradley_ainley", "bradley", "ainley_top"),
    ("hud_brigh", "huddersfield", "brighouse"),
    ("a629", "huddersfield", "ainley_top"),
    ("ainley_greet", "ainley_top", "greetland"),
    ("ainley_brigh", "ainley_top", "brighouse"),
    ("greet_halifax", "greetland", "halifax"),
    ("brigh_baliff", "brighouse", "baliff_bridge"),
    ("brigh_queen", "brighouse", "queensbury"),
    ("baliff_halifax", "baliff_bridge", "halifax"),
    ("queen_halifax", "queensbury", "halifax"),
    ("ainley_halifax", "halifax", "ainley_top"),
)
# station type -> (station, city) in the order vehicles are spread over them
STATIONS = {
    "fire_station": (("fire_hud", "huddersfield"), ("fire_hal", "halifax")),
    "police_station": (
        ("police_queen", "queensbury"),
        ("police_bradley", "bradley"),
        ("police_halifax", "halifax"),
        ("police_huddersfield", "huddersfield"),
    ),
    "hospital": (
        ("huddersfield_hospital", "huddersfield"),
        ("halifax_hospital", "halifax"),
        ("brighouse_hospital", "brighouse"),
    ),
    "garage": (
        ("garage_halifax", "halifax"),
        ("garage_huddersfield", "huddersfield"),
        ("garage_brighouse", "brighouse"),
        ("garage_queensbury", "queensbury"),
    ),
}
# vehicle type -> (speed, station type)
VEHICLES = {
    "ambulance": ("1", "hospital"),
    "fire_brigade": ("0.8", "fire_station"),
    "police_car": ("1.2", "police_station"),
    "tow_truck": ("0.8", "garage"),
}


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def make_problem(
    num_accidents: int,
    num_victims: int,
    num_cars: int,
    num_ambulances: int,
    num_fire_brigades: int,
    num_police_cars: int,
    num_tow_trucks: int,
    seed: int | None = None,
) -> str:
    """Generate a Road Traffic Accident Management task.

    Each accident location lies in a uniform town other than huddersfield and
    brighouse; every victim and car is at a uniform accident location, uncertified,
    and trapped / on fire with probability 1/2. Route lengths are uniform in 2..10.
    Vehicles of each type are spread round-robin over their stations. The goal
    delivers every victim and car and brings every vehicle back to its station.
    """
    counts = {
        "ambulance": num_ambulances,
        "fire_brigade": num_fire_brigades,
        "police_car": num_police_cars,
        "tow_truck": num_tow_trucks,
    }
    for name, value in (
        ("num_accidents", num_accidents),
        ("num_victims", num_victims),
        ("num_cars", num_cars),
        ("num_ambulances", num_ambulances),
        ("num_fire_brigades", num_fire_brigades),
        ("num_police_cars", num_police_cars),
        ("num_tow_trucks", num_tow_trucks),
    ):
        if not _is_int(value) or value < 1:
            raise ValueError(f"{name} must be an integer at least 1")

    rng = random.Random(seed)
    vehicles: list[tuple[str, str]] = []
    homes: list[str] = []
    for kind, count in counts.items():
        stations = STATIONS[VEHICLES[kind][1]]
        vehicles += [(f"{kind}{i}", kind) for i in range(count)]
        homes += [f"(at {kind}{i} {stations[i % len(stations)][0]})" for i in range(count)]
    init = [f"(= (speed {name}) {VEHICLES[kind][0]})" for name, kind in vehicles]
    init += [f"(in_city accident_location{a} {rng.choice(ACCIDENT_CITIES)})" for a in range(num_accidents)]
    init += [f"(in_city {station} {city})" for stations in STATIONS.values() for station, city in stations]
    for route, a, b in ROUTES:
        init += [f"(route_available {route})", f"(connects {route} {a} {b})", f"(connects {route} {b} {a})"]
    init += [f"(= (route-length {route}) {rng.randint(2, 10)})" for route, _, _ in ROUTES]
    for i in range(num_victims):
        state = "trapped" if rng.random() < 0.5 else "untrapped"
        init += [
            f"(at acc_victim{i} accident_location{rng.randrange(num_accidents)})",
            f"(uncertified acc_victim{i})",
            f"({state} acc_victim{i})",
        ]
    for i in range(num_cars):
        state = "on_fire" if rng.random() < 0.5 else "off_fire"
        init += [
            f"(at car{i} accident_location{rng.randrange(num_accidents)})",
            f"(uncertified car{i})",
            f"({state} car{i})",
        ]
    init += [f"(available {name})" for name, _ in vehicles]
    init += homes
    goals = [f"(delivered acc_victim{i})" for i in range(num_victims)]
    goals += [f"(delivered car{i})" for i in range(num_cars)]
    goals += homes

    objects = [
        " ".join(f"accident{a}" for a in range(num_accidents)) + " - accident",
        " ".join(f"accident_location{a}" for a in range(num_accidents)) + " - accident_location",
        " ".join(f"acc_victim{i}" for i in range(num_victims)) + " - acc_victim",
    ]
    objects += [" ".join(name for name, k in vehicles if k == kind) + f" - {kind}" for kind in VEHICLES]
    objects.append(" ".join(f"car{i}" for i in range(num_cars)) + " - car")
    objects += [" ".join(station for station, _ in stations) + f" - {kind}" for kind, stations in STATIONS.items()]
    objects.append(" ".join(CITIES) + " - city")
    objects.append(" ".join(route for route, _, _ in ROUTES) + " - route")
    nl = "\n"
    return (f"""(define (problem rtam_{num_accidents}_{num_victims}_{num_cars}) (:domain rtam)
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
""").lower()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a temporal Road Traffic Accident Management PDDL problem.")
    parser.add_argument("-a", "--num-accidents", type=int, required=True)
    parser.add_argument("-v", "--num-victims", type=int, required=True)
    parser.add_argument("-c", "--num-cars", type=int, required=True)
    parser.add_argument("--num-ambulances", type=int, required=True)
    parser.add_argument("--num-fire-brigades", type=int, required=True)
    parser.add_argument("--num-police-cars", type=int, required=True)
    parser.add_argument("--num-tow-trucks", type=int, required=True)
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
