import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.map_analyzer import generator
from pypddl_datasets.generators.temporal.ipc.map_analyzer.generator import main, make_problem


@pytest.mark.parametrize("rows,columns,cars,garages", [(3, 3, 4, 2), (5, 5, 5, 3)])
def test_map_analyzer_structure(rows: int, columns: int, cars: int, garages: int) -> None:
    problem = make_problem(rows, columns, cars, garages, seed=4)
    assert problem == make_problem(rows, columns, cars, garages, seed=4)
    init, goal = problem.split("(:init", 1)[1].split("(:goal", 1)
    distances = {(a, b): int(d) for a, b, d in re.findall(r"\(= \(distance (\S+) (\S+)\) (\d+)\)", init)}
    edges = rows * (columns - 1) + columns * (rows - 1)
    assert len(distances) == len(re.findall(r"\(connected ", init)) == 2 * edges
    assert all(1 <= d <= 100 and distances[b, a] == d for (a, b), d in distances.items())
    assert all(1 <= int(s) <= 15 for s in re.findall(r"\(= \(speed car\d+\) (\d+)\)", init))
    assert len(re.findall(r"\(available road\d+\)", init)) == rows + 2
    assert len(re.findall(r"\(clear ", init)) == rows * columns
    assert set(re.findall(r"\(at_garage garage\d+ junction(\d+)-\d+\)", init)) == {"0"}
    assert set(re.findall(r"\(arrived car\d+ junction(\d+)-\d+\)", goal)) == {str(rows - 1)}
    assert "(= (build-time) 5)" in init and "(= (remove-time) 3)" in init


def test_map_analyzer_parses_strictly(tmp_path: Path) -> None:
    (tmp_path / "p.pddl").write_text(make_problem(3, 3, 4, 2, seed=1))
    options = ParserOptions()
    options.strict = True
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_map_analyzer_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["3", "4", "2", "1", "-s", "9"]) == 0
    assert capsys.readouterr().out == make_problem(3, 4, 2, 1, seed=9)
    with pytest.raises(ValueError, match="num_garages"):
        make_problem(3, 3, 1, 0)
