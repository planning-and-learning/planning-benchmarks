import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.pipesworld_notankage import generator
from pypddl_datasets.generators.temporal.ipc.pipesworld_notankage.generator import main, make_problem


@pytest.mark.parametrize("variant,domain", [("time", "domain.pddl"), ("deadlines", "domain_deadlines.pddl")])
def test_variants_parse_strict(variant: str, domain: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    for network, batches, goals in ((1, 6, 2), (5, 22, 4)):
        (tmp_path / "p.pddl").write_text(make_problem(network, batches, goals, seed=2, variant=variant))
        Parser(Path(generator.__file__).with_name(domain), options).parse_task(tmp_path / "p.pddl")


def test_speeds_metric_and_deadlines() -> None:
    problem = make_problem(4, 16, 5, seed=7, variant="deadlines")
    assert problem == make_problem(4, 16, 5, seed=7, variant="deadlines")
    speeds = dict(re.findall(r"\(= \(speed (s\d+)\) (\d+)\)", problem))
    assert speeds == {"s12": "2", "s13": "2", "s23": "3", "s34": "1"}
    assert problem.rstrip().endswith("(:metric minimize (total-time)))")
    assert problem.count("(deliverable b") == 16 + 5
    goals = re.findall(r"\(on (b\d+) a\d+\)", problem.split("(:goal", 1)[1])
    deadlines = dict((b, float(t)) for t, b in re.findall(r"\(at ([\d.]+) \(not \(deliverable (b\d+)\)\)\)", problem))
    assert sorted(deadlines) == sorted(goals) and all(0.5 < t < 40 for t in deadlines.values())
    time = make_problem(4, 16, 5, seed=7)
    assert "deliverable" not in time and "tank-slot" not in time and "(normal s12)" in time


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-n", "2", "-b", "10", "-g", "3", "--seed", "4", "-v", "deadlines"]) == 0
    assert capsys.readouterr().out == make_problem(2, 10, 3, seed=4, variant="deadlines")
    with pytest.raises(ValueError, match="num_goals"):
        make_problem(1, 6, 2.0)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 6, 2, variant="constraints")
