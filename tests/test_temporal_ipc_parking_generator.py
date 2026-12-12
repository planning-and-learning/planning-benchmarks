from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.parking import generator
from pypddl_datasets.generators.temporal.ipc.parking.generator import main, make_problem


# IPC 2011: cars = 2 * curbs - 3 (goal has cars behind cars); IPC 2014: curbs = 2 * cars - 4 (no behind goals)
@pytest.mark.parametrize("curbs,cars,behind_goals", [(7, 11, 4), (13, 22, 9), (16, 10, 0), (26, 15, 0)])
def test_parking_temporal_structure(curbs: int, cars: int, behind_goals: int, tmp_path: Path) -> None:
    problem = make_problem(curbs, cars, seed=4)
    assert problem == make_problem(curbs, cars, seed=4) and problem == problem.lower()
    init, goal = problem.split("(:init", 1)[1].split("(:goal", 1)
    assert -(-cars // 2) <= init.count("(at-curb ") <= min(curbs, cars)
    assert goal.count("(at-curb-num ") == min(curbs, cars) and goal.count("(behind-car ") == behind_goals
    assert "total-cost" not in problem and "(:metric minimize (total-time))" in problem
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(problem)
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-c", "8", "-n", "13", "-s", "5"]) == 0
    assert capsys.readouterr().out == make_problem(8, 13, seed=5)
    with pytest.raises(ValueError, match="num_curbs"):
        make_problem(1, 1)
    with pytest.raises(ValueError, match="num_cars"):
        make_problem(4, 7)
