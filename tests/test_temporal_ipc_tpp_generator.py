import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.tpp import generator
from pypddl_datasets.generators.temporal.ipc.tpp.generator import main, make_problem


def test_metric_time_values() -> None:
    problem = make_problem(6, 12, 6, 3, seed=4)
    assert problem == make_problem(6, 12, 6, 3, seed=4)
    sale: dict[str, int] = {}
    for good, quantity in re.findall(r"\(= \(on-sale (goods\d+) market\d+\) (\d+)\)", problem):
        assert 0 <= int(quantity) <= 20
        sale[good] = sale.get(good, 0) + int(quantity)
    for good, request in re.findall(r"\(= \(request (goods\d+)\) (\d+)\)", problem):
        assert 1 <= int(request) <= sale[good]
    assert all(1 <= int(p) <= 50 for p in re.findall(r"\(= \(price \S+ \S+\) (\d+)\)", problem))
    costs = {(a, b): float(c) for a, b, c in re.findall(r"\(= \(drive-cost (\S+) (\S+)\) ([\d.]+)\)", problem)}
    times = {(a, b): float(c) for a, b, c in re.findall(r"\(= \(drive-time (\S+) (\S+)\) ([\d.]+)\)", problem)}
    assert costs.keys() == times.keys() and all(times[k] == 3 * c and 1 <= c <= 999 for k, c in costs.items())
    assert len([k for k in costs if k[0].startswith("depot")]) == 3  # one market per depot
    assert all(0.75 <= float(r) <= 0.9 for r in re.findall(r"\(= \(rebate-rate \S+\) ([\d.]+)\)", problem))
    assert re.search(r"\(:metric minimize \(\+ \(\* 1\.\d \(total-cost\)\)\(total-time\)\)\)", problem)
    assert "(:constraints" not in problem


@pytest.mark.parametrize("level", [1, 2, 3])
def test_constraint_levels(level: int) -> None:
    problem = make_problem(4, 12, 3, 2, seed=level, variant="constraints", level=level)
    assert "(:domain tpp-metrictimeconstraints)" in problem
    assert len(re.findall(r"\(connected depot", problem)) == 2 * 4  # every depot to every market
    assert len(re.findall(r"\(connected market\d+ market", problem)) == 4 * 3
    constraints = problem.split("(:constraints", 1)[1]
    assert ("at-most-once" in constraints) == (level >= 2) and ("sometime-before" in constraints) == (level >= 2)
    assert ("always-within" in constraints) == (level == 3)


@pytest.mark.parametrize("variant", ["metric_time", "constraints"])
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = "domain.pddl" if variant == "metric_time" else "domain_constraints.pddl"
    for args in ((1, 1, 1, 1), (5, 12, 3, 2)):
        (tmp_path / "p.pddl").write_text(make_problem(*args, seed=2, variant=variant))
        Parser(Path(generator.__file__).with_name(domain), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-m", "3", "-g", "7", "-t", "2", "-s", "5", "-v", "constraints", "--level", "2"]) == 0
    assert capsys.readouterr().out == make_problem(3, 7, 2, seed=5, variant="constraints", level=2)
    with pytest.raises(ValueError, match="num_goods"):
        make_problem(3, 0, 1)
    with pytest.raises(ValueError, match="variant"):
        make_problem(3, 1, 1, variant="propositional")
    with pytest.raises(ValueError, match="level"):
        make_problem(3, 1, 1, level=0)
