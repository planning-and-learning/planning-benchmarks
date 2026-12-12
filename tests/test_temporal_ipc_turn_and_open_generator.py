import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.turn_and_open import generator
from pypddl_datasets.generators.temporal.ipc.turn_and_open.generator import main, make_problem


@pytest.mark.parametrize("robots,rooms,balls", [(2, 8, 10), (5, 14, 60)])
def test_turn_and_open_structure(robots: int, rooms: int, balls: int) -> None:
    problem = make_problem(robots, rooms, balls, seed=2)
    assert problem == make_problem(robots, rooms, balls, seed=2)
    init, goal = problem.split("(:init", 1)[1].split("(:goal", 1)
    assert re.findall(r"\(closed door(\d+)\)", init) == [str(d) for d in range(1, rooms)]
    connected = re.findall(r"\(connected room(\d+) room(\d+) door(\d+)\)", init)
    assert len(connected) == 2 * (rooms - 1)
    assert all(abs(int(a) - int(b)) == 1 and int(d) == min(int(a), int(b)) for a, b, d in connected)
    assert len(re.findall(r"\(at-robby robot\d+ room\d+\)", init)) == robots
    assert len(re.findall(r"\(free robot\d+ [rl]gripper\d+\)", init)) == 2 * robots
    for part in (init, goal):
        rooms_used = re.findall(r"\(at ball\d+ room(\d+)\)", part)
        assert len(rooms_used) == balls and all(1 <= int(r) <= rooms for r in rooms_used)


def test_turn_and_open_parses_strictly(tmp_path: Path) -> None:
    (tmp_path / "p.pddl").write_text(make_problem(2, 4, 5, seed=1))
    options = ParserOptions()
    options.strict = True
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_turn_and_open_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-r", "2", "-n", "3", "-b", "4", "-s", "5"]) == 0
    assert capsys.readouterr().out == make_problem(2, 3, 4, seed=5)
    with pytest.raises(ValueError, match="num_rooms"):
        make_problem(1, 1, 1)
