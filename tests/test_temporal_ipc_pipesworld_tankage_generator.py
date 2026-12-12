import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.classical.ipc.pipesworld_tankage.generator import make_problem as make_strips_problem
from pypddl_datasets.generators.temporal.ipc.pipesworld_tankage import generator
from pypddl_datasets.generators.temporal.ipc.pipesworld_tankage.generator import main, make_problem


@pytest.mark.parametrize("variant,domain", [("time", "domain.pddl"), ("constraints", "domain_constraints.pddl")])
def test_variants_parse_strict(variant: str, domain: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    for network, batches, goals in ((1, 8, 3), (5, 26, 4)):
        (tmp_path / "p.pddl").write_text(make_problem(network, batches, goals, seed=2, variant=variant))
        Parser(Path(generator.__file__).with_name(domain), options).parse_task(tmp_path / "p.pddl")


def test_time_is_the_strips_task_with_speeds_and_metric() -> None:
    problem = make_problem(5, 24, 5, tankage=80, seed=3)
    assert problem == make_problem(5, 24, 5, tankage=80, seed=3)
    speeds = re.findall(r"\(= \(speed s\d+\) \d+\)\n    ", problem)
    assert len(speeds) == 5 and "(= (speed s15) 4)" in problem
    stripped = problem.replace("".join(speeds), "").replace("\n  (:metric minimize (total-time))", "")
    assert stripped == make_strips_problem(5, 24, 5, tankage=80, seed=3)


def test_constraints_structure() -> None:
    problem = make_problem(3, 18, 6, seed=5, variant="constraints")
    assert "(:requirements :constraints)" in problem and "tank-slot" not in problem and ":metric" not in problem
    init, goal = problem.split("(:goal", 1)
    goal, constraints = goal.split("(:constraints", 1)
    goals = re.findall(r"\(on (b\d+ a\d+)\)", goal)
    assert sorted(re.findall(r"\(within [\d.]+ \(on (b\d+ a\d+)\)\)", constraints)) == sorted(goals)
    always = r"\(always-within [\d.]+ \((on b\d+ a\d+)\) \((?:on|first|last|follow) [^)]*\)\)"
    conditions = re.findall(always, constraints)
    assert 9 <= len(conditions) <= 18 and len(conditions) == constraints.count("always-within")
    assert not {f"({c})" for c in conditions} & set(re.findall(r"\(on b\d+ a\d+\)", init + goal))


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-n", "2", "-b", "12", "-g", "3", "-t", "30", "--seed", "4"]) == 0
    assert capsys.readouterr().out == make_problem(2, 12, 3, tankage=30, seed=4)
    assert main(["-n", "2", "-b", "12", "-g", "3", "--seed", "4", "-v", "constraints"]) == 0
    assert capsys.readouterr().out == make_problem(2, 12, 3, seed=4, variant="constraints")
    with pytest.raises(ValueError, match="tankage"):
        make_problem(1, 6, 2, tankage=None)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 6, 2, variant="deadlines")
