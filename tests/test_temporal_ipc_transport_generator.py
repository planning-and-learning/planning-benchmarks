import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.transport import generator
from pypddl_datasets.generators.temporal.ipc.transport.generator import KINDS, main, make_problem


def _roads(problem: str) -> dict[tuple[str, str], tuple[int, int]]:
    lengths = re.findall(r"\(= \(road-length (\S+) (\S+)\) (\d+)\)", problem)
    fuel = dict(((a, b), int(f)) for a, b, f in re.findall(r"\(= \(fuel-demand (\S+) (\S+)\) (\d+)\)", problem))
    return {(a, b): (int(length), fuel[a, b]) for a, b, length in lengths}


@pytest.mark.parametrize("kind", ["city", "two-cities"])
def test_euclidean_kinds(kind: str) -> None:
    problem = make_problem(10, 3, 8, seed=4, kind=kind)
    assert problem == make_problem(10, 3, 8, seed=4, kind=kind)
    roads = _roads(problem)
    assert all(roads[b, a] == value for (a, b), value in roads.items())
    highway = [road for road in roads if road[0][:6] != road[1][:6]]
    assert len(highway) == (2 if kind == "two-cities" else 0)
    for road, (length, fuel) in roads.items():
        assert fuel in ({(length + 1) // 2} if road in highway else {2 * length - 1, 2 * length})
    stations = re.findall(r"\(has-petrol-station (\S+)\)", problem)
    assert stations == (["city-loc-1"] if kind == "city" else sorted(highway[0]))
    assert all(1 <= int(s) <= 99 for s in re.findall(r"package-size \S+\) (\d+)", problem))
    assert len(set(re.findall(r"\(= \(fuel-(?:max|left) truck-\d\) (\d+)\)", problem))) == 1
    assert problem.count("(= (capacity") == problem.count("(= (capacity truck-") == 3
    if kind == "two-cities":
        goal = problem.split("(:goal")[1]
        assert len(re.findall(r"\(at package-\d+ city-2-", goal)) == 8


def test_hubs() -> None:
    problem = make_problem(6, 4, 20, seed=1, kind="hubs", num_hubs=7)
    roads = _roads(problem)
    assert roads["hub-1", "hub-2"] == (20, 14) and roads["hub-2", "hub-1"] == (25, 16)
    assert roads["hub-6", "hub-0"] == roads["hub-0", "hub-6"] == (20, 15)
    for i in range(7):
        city = [road for road in roads if road[0].startswith(f"city-{i}-") and road[1].startswith(f"city-{i}-")]
        assert len(city) == 2 * 6 and all(roads[road] == (10, 12) for road in city)
        assert len([road for road in roads if road[0] == f"hub-{i}" and road[1].startswith("city")]) == 1
    assert "(= (fuel-max ctruck-0-0) 124)" in problem and "(= (fuel-max truck-0) 105)" in problem
    assert "(at package-3 city-3-" in problem and "(at package-3 city-6-" in problem.split("(:goal")[1]
    assert "(= (package-size package-3) 20)" in problem and "(at ctruck-6-0 hub-6)" in problem.split("(:goal")[1]


@pytest.mark.parametrize("kind", KINDS)
def test_kinds_parse_strict(kind: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(make_problem(5, 2, 4, seed=1, kind=kind))
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["3", "2", "4", "-s", "5", "-k", "hubs", "--num-hubs", "4"]) == 0
    assert capsys.readouterr().out == make_problem(3, 2, 4, seed=5, kind="hubs", num_hubs=4)
    with pytest.raises(ValueError, match="kind"):
        make_problem(3, 2, 4, kind="three-cities")
    with pytest.raises(ValueError, match="num_nodes"):
        make_problem(1, 2, 4)
    with pytest.raises(ValueError, match="num_hubs"):
        make_problem(3, 2, 4, kind="hubs", num_hubs=2)
