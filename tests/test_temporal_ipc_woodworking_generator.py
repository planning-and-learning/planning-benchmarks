import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.woodworking import generator
from pypddl_datasets.generators.temporal.ipc.woodworking.generator import TASK_TYPES, main, make_problem


@pytest.mark.parametrize("task_type", TASK_TYPES)
@pytest.mark.parametrize("parts", [1, 3, 12])
def test_woodworking_temporal_structure(task_type: str, parts: int, tmp_path: Path) -> None:
    problem = make_problem(parts, seed=7, task_type=task_type)
    assert problem == make_problem(parts, seed=7, task_type=task_type) and problem == problem.lower()
    init, goal = problem.split("(:init", 1)[1].split("(:goal", 1)
    sizes = [int(s) for s in re.findall(r"\(= \(goal-size p\d+\) (\d+)\)", init)]
    assert len(sizes) == parts and all(5 <= s <= 15 for s in sizes)
    assert goal.count("(available p") == parts and "(:metric minimize (total-time))" in problem
    if task_type == "sawing":
        assert "grind-treatment-change" not in init and "(available p" not in init
        assert len(re.findall(r"\bhighspeed-saw\d+ ", problem.split("(:init", maxsplit=1)[0])) == parts // 5 + 1
        assert "(colour" not in goal and "(treatment" not in goal
    if task_type == "painting":
        assert goal.count("(colour ") == parts and "natural" not in goal
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(problem)
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_general_tasks_follow_upstream_rates() -> None:
    problems = [make_problem(10, seed=seed) for seed in range(40)]
    inits = [p.split("(:init", 1)[1].split("(:goal", 1)[0] for p in problems]
    assert 0.12 < sum(i.count("(available p") for i in inits) / 400 < 0.28
    goal_props = re.compile(r"\((?:colour|wood|treatment|surface-condition) p")
    goals = sum(len(goal_props.findall(p.split("(:goal", 1)[1])) for p in problems)
    assert 2.3 < goals / 400 < 2.9  # 2, 2, 2, 3, 4 goal properties per part


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-p", "6", "-s", "5", "-t", "painting"]) == 0
    assert capsys.readouterr().out == make_problem(6, seed=5, task_type="painting")
    with pytest.raises(ValueError, match="num_parts"):
        make_problem(0)
    with pytest.raises(ValueError, match="task_type"):
        make_problem(3, task_type="cutting")
