import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.pegsol import generator
from pypddl_datasets.generators.temporal.ipc.pegsol.generator import main, make_problem


@pytest.mark.parametrize("pegs", [1, 5, 18, 32])
def test_pegsol_temporal_structure(pegs: int, tmp_path: Path) -> None:
    problem = make_problem(pegs, seed=3)
    assert problem == make_problem(pegs, seed=3) and problem == problem.lower()
    init = problem.split("(:init", 1)[1].split("(:goal", 1)[0]
    assert len(re.findall(r"\(occupied ", init)) == pegs and len(re.findall(r"\(free ", init)) == 33 - pegs
    assert init.count("(in-line ") == 76
    assert "total-cost" not in problem and "move-ended" not in problem
    assert "(:domain pegsolitaire-temporal)" in problem and "(:metric minimize (total-time))" in problem
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(problem)
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-n", "9", "-s", "5"]) == 0
    assert capsys.readouterr().out == make_problem(9, seed=5)
    with pytest.raises(ValueError, match="num_pegs"):
        make_problem(0)
    with pytest.raises(ValueError, match="num_pegs"):
        make_problem(33)
