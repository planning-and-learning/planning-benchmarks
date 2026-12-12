import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.road_traffic_accident_management import generator
from pypddl_datasets.generators.temporal.ipc.road_traffic_accident_management.generator import main, make_problem

DATA = Path(__file__).resolve().parents[1] / "data/temporal"
REFERENCE = DATA / "ipc2014/road-traffic-accident-management-temporal-satisficing"


def facts(text: str, pattern: str) -> list[str]:
    return sorted(re.findall(pattern, text.lower()))


def test_rtam_map_and_stations_match_ipc() -> None:
    reference = (REFERENCE / "instance-1.pddl").read_text()
    problem = make_problem(4, 30, 28, 4, 3, 5, 7, seed=1)
    assert problem == make_problem(4, 30, 28, 4, 3, 5, 7, seed=1)
    for pattern in (
        r"\(connects [^)]*\)",
        r"\(route_available [^)]*\)",
        r"\(in_city (?!accident)[^)]*\)",
        r"\(at (?:ambulance|fire_brigade|police_car|tow_truck)[^)]*\)",
        r"\(= \(speed [^)]*\) [\d.]+\)",
    ):
        assert facts(problem, pattern) == facts(reference, pattern), pattern
    assert problem.split("(:objects")[1].split("(:init")[0].split() == (
        reference.lower().split("(:objects")[1].split("(:init")[0].split()
    )


def test_rtam_values() -> None:
    problem = make_problem(5, 40, 30, 1, 1, 1, 3, seed=2)
    init, goal = problem.split("(:init", 1)[1].split("(:goal", 1)
    assert all(2 <= int(v) <= 10 for v in re.findall(r"route-length \S+\) (\d+)", init))
    assert len(re.findall(r"\((?:un)?trapped acc_victim\d+\)", init)) == 40
    assert len(re.findall(r"\((?:on|off)_fire car\d+\)", init)) == 30
    assert len(re.findall(r"\(uncertified ", init)) == 70
    assert not re.search(r"in_city accident_location\d+ (?:huddersfield|brighouse)", init)
    assert len(re.findall(r"\(delivered ", goal)) == 70 and len(re.findall(r"\(at ", goal)) == 6


def test_rtam_parses_strictly(tmp_path: Path) -> None:
    (tmp_path / "p.pddl").write_text(make_problem(2, 5, 3, 1, 1, 1, 1, seed=1))
    options = ParserOptions()
    options.strict = True
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_rtam_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    argv = ["-a", "2", "-v", "3", "-c", "2", "--num-ambulances", "1", "--num-fire-brigades", "1"]
    assert main([*argv, "--num-police-cars", "2", "--num-tow-trucks", "1", "-s", "3"]) == 0
    assert capsys.readouterr().out == make_problem(2, 3, 2, 1, 1, 2, 1, seed=3)
    with pytest.raises(ValueError, match="num_tow_trucks"):
        make_problem(1, 1, 1, 1, 1, 1, 0)
