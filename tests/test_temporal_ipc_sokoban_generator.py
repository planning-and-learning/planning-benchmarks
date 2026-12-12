import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.sokoban import generator
from pypddl_datasets.generators.temporal.ipc.sokoban.generator import main, make_problem


@pytest.mark.parametrize("grid,directions", [("square", 4), ("hex", 6)])
def test_sokoban_temporal_structure(grid: str, directions: int, tmp_path: Path) -> None:
    problem = make_problem(12, 9, 25, 4, 3, seed=1, grid=grid)
    assert problem == make_problem(12, 9, 25, 4, 3, seed=1, grid=grid) and problem == problem.lower()
    assert len(set(re.findall(r"dir-[a-z]+", problem))) == directions
    assert len(set(re.findall(r"\(at (player-\d+) ", problem))) == 3
    assert len(set(re.findall(r"\(at (stone-\d+) ", problem))) == 4
    assert problem.split("(:goal", 1)[1].count("(at-goal ") == 4
    assert "total-cost" not in problem and "(:domain sokoban-temporal)" in problem
    assert "(:metric minimize (total-time))" in problem
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(problem)
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-x", "10", "-y", "8", "-f", "20", "-b", "3", "-p", "2", "-s", "5", "-g", "hex"]) == 0
    assert capsys.readouterr().out == make_problem(10, 8, 20, 3, 2, seed=5, grid="hex")
    with pytest.raises(ValueError, match="num_players"):
        make_problem(10, 8, 20, 3, 0)
    with pytest.raises(ValueError, match="grid"):
        make_problem(10, 8, 20, 3, 2, grid="triangle")
