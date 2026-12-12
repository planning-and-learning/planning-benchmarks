import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.zenotravel import generator
from pypddl_datasets.generators.temporal.ipc.zenotravel.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain.pddl" if variant == "time" else f"domain_{variant}.pddl")
    problem = make_problem(4, 2, 5, seed=1, variant=variant)
    assert problem == make_problem(4, 2, 5, seed=1, variant=variant) == problem.lower()
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")
    assert "(:domain zeno-travel)" in problem and "(:metric minimize" in problem


@pytest.mark.parametrize("cities,planes,people", [(1, 1, 1), (3, 2, 5), (35, 5, 30)])
def test_time_values_follow_zenogenerator(cities: int, planes: int, people: int) -> None:
    problem = make_problem(cities, planes, people, seed=4)
    init = problem.split("(:init", 1)[1].split("(:goal", 1)[0]
    distances = {(a, b): int(d) for a, b, d in re.findall(r"\(= \(distance (\w+) (\w+)\) (\d+)\)", init)}
    assert len(distances) == cities * cities
    assert all(d == 0 if a == b else 500 <= d < 1000 and distances[b, a] == d for (a, b), d in distances.items())
    for plane in range(1, planes + 1):
        value = {k: int(v) for k, v in re.findall(rf"\(= \(([a-z-]+) plane{plane}\) (\d+)\)", init)}
        burn, speed = value["slow-burn"], value["slow-speed"]
        assert 1 <= burn <= 5 and 100 <= speed < 200 and speed <= value["fast-speed"] <= 3 * speed
        assert value["fuel"] < burn * 1000 < value["capacity"] and 2 * burn <= value["fast-burn"] <= 4 * burn
        assert 2 <= value["refuel-rate"] <= 2 * burn * 1000
    assert "(= (boarding-time) 0.3)" in init and "(= (debarking-time) 0.6)" in init
    metric = r"\(:metric minimize \(\+ \(\* [1-5] \(total-time\)\) \(\* 0\.00[1-5] \(total-fuel-used\)\)\)\)"
    assert re.search(metric, problem)


def test_simple_time_fuel_levels_and_goal_rates() -> None:
    problems = [make_problem(5, 20, 20, seed=seed, variant="simple_time") for seed in range(30)]
    levels = [int(level) for p in problems for level in re.findall(r"\(fuel-level plane\d+ fl(\d)\)", p)]
    assert len(levels) == 600 and set(levels) == set(range(7))
    goals = [p.split("(:goal", 1)[1] for p in problems]
    assert 0.24 < sum(g.count("(at plane") for g in goals) / 600 < 0.36
    assert sum(g.count("(at person") for g in goals) / 600 > 0.93
    assert all(p.endswith("(:metric minimize (total-time))\n)\n") for p in problems)


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-c", "3", "-a", "2", "-p", "4", "-s", "5", "-v", "simple_time"]) == 0
    assert capsys.readouterr().out == make_problem(3, 2, 4, seed=5, variant="simple_time")
    with pytest.raises(ValueError, match="num_planes"):
        make_problem(3, 0, 1)
    with pytest.raises(ValueError, match="num_people"):
        make_problem(3, 1, True)
    with pytest.raises(ValueError, match="distance"):
        make_problem(3, 1, 1, distance=1)
    with pytest.raises(ValueError, match="variant"):
        make_problem(3, 1, 1, variant="numeric")
