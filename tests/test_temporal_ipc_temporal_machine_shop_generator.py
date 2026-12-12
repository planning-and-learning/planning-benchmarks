import re
from collections import Counter
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.temporal_machine_shop import generator
from pypddl_datasets.generators.temporal.ipc.temporal_machine_shop.generator import main, make_problem


def test_tms_goals_pair_up_every_piece() -> None:
    problem = make_problem(4, 6, 10, seed=3)
    assert problem == make_problem(4, 6, 10, seed=3)
    assert "kiln0 - (either kiln8 kiln20)" in problem and "(:init\n  (energy)\n)" in problem
    kinds = Counter(re.findall(r"- piecetype(\d)", problem))
    assert kinds == {"1": 4, "2": 6, "3": 10}
    goals = re.findall(r"\(baked-structure (\w+) (\w+)\)", problem)
    assert len(goals) == 10
    assert sorted(p for goal in goals for p in goal) == sorted(re.findall(r"(p\w+) - piecetype", problem))


def test_tms_parses_strictly(tmp_path: Path) -> None:
    (tmp_path / "p.pddl").write_text(make_problem(2, 3, 5, seed=1))
    options = ParserOptions()
    options.strict = True
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_tms_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--num-type1", "2", "--num-type2", "3", "--num-type3", "5", "-s", "7"]) == 0
    assert capsys.readouterr().out == make_problem(2, 3, 5, seed=7)
    with pytest.raises(ValueError, match="num_type2"):
        make_problem(2, -1, 5)
    with pytest.raises(ValueError, match="even"):
        make_problem(1, 1, 1)
