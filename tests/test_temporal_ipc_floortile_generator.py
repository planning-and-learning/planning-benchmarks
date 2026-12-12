import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.floortile import generator
from pypddl_datasets.generators.temporal.ipc.floortile.generator import main, make_problem


@pytest.mark.parametrize("rows,columns,robots", [(3, 3, 2), (4, 4, 3), (5, 5, 3), (7, 7, 1)])
def test_floortile_temporal_structure(rows: int, columns: int, robots: int, tmp_path: Path) -> None:
    problem = make_problem(rows, columns, robots, seed=2)
    assert problem == make_problem(rows, columns, robots, seed=2) and problem == problem.lower()
    starts = re.findall(r"\(robot-at robot\d+ tile_(\d+)-(\d+)\)", problem)
    assert len(starts) == robots and len({c for _, c in starts}) == robots
    assert all(0 <= int(r) <= rows for r, _ in starts)
    assert problem.split("(:goal", 1)[1].count("(painted ") == rows * columns
    assert "total-cost" not in problem and "(:metric minimize (total-time))" in problem
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(problem)
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-r", "4", "-c", "4", "-n", "2", "-s", "5"]) == 0
    assert capsys.readouterr().out == make_problem(4, 4, 2, seed=5)
    with pytest.raises(ValueError, match="num_rows"):
        make_problem(0, 3, 1)
    with pytest.raises(ValueError, match="num_robots"):
        make_problem(3, 2, 3)
