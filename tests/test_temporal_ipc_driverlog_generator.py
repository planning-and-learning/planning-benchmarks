import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.driverlog import generator
from pypddl_datasets.generators.temporal.ipc.driverlog.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain.pddl" if variant == "time" else f"domain_{variant}.pddl")
    problem = make_problem(5, 2, 4, 2, seed=1, variant=variant)
    assert problem == make_problem(5, 2, 4, 2, seed=1, variant=variant) == problem.lower()
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")
    assert "(:domain driverlog)" in problem and "(:metric minimize (total-time))" in problem
    assert ("time-to-walk" in problem) == ("time-to-drive" in problem) == (variant == "time")


@pytest.mark.parametrize("junctions", [1, 3, 20])
def test_time_values_cover_every_path_and_link(junctions: int) -> None:
    problem = make_problem(junctions, 3, 5, 2, seed=junctions)
    init = problem.split("(:init", 1)[1].split("(:goal", 1)[0]
    walk = {(a, b): int(v) for a, b, v in re.findall(r"\(= \(time-to-walk (\S+) (\S+)\) (\d+)\)", init)}
    drive = {(a, b): int(v) for a, b, v in re.findall(r"\(= \(time-to-drive (\S+) (\S+)\) (\d+)\)", init)}
    assert set(walk) == set(re.findall(r"\(path (\S+) (\S+)\)", init))
    assert set(drive) == set(re.findall(r"\(link (\S+) (\S+)\)", init))
    for times in (walk, drive):
        assert all(1 <= v <= 100 and times[b, a] == v for (a, b), v in times.items())


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-l", "4", "-d", "2", "-p", "3", "-t", "2", "-s", "5", "-v", "simple_time"]) == 0
    assert capsys.readouterr().out == make_problem(4, 2, 3, 2, seed=5, variant="simple_time")
    with pytest.raises(ValueError, match="num_trucks"):
        make_problem(3, 1, 1, 0)
    with pytest.raises(ValueError, match="distance"):
        make_problem(3, 1, 1, 1, distance=0)
    with pytest.raises(ValueError, match="num_drivers"):
        make_problem(3, True, 1, 1)
    with pytest.raises(ValueError, match="variant"):
        make_problem(3, 1, 1, 1, variant="numeric")
