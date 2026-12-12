import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.model_train import generator
from pypddl_datasets.generators.temporal.ipc.model_train.generator import LAYOUTS, main, make_problem


def test_loop_layout() -> None:
    problem = make_problem(8, 5, seed=3)
    assert problem == make_problem(8, 5, seed=3)
    assert len(re.findall(r" - segment", problem)) == 23 and len(re.findall(r" - switch", problem)) == 16
    assert "(= (segment-length seg-goal) 188)" in problem
    trains = re.findall(r"(train\d+) - train", problem)
    assert len(trains) == 5
    for train in trains:
        length = int(re.findall(rf"\(= \(train-length {train}\) (\d+)\)", problem)[0])
        assert 10 <= length <= 100
        assert f"(= (tail-segment-position {train}) {100 - length})" in problem
        assert f"(head-segment {train} seg-hor{train[5:]})" in problem.split("(:goal")[1]
        assert f"(visited-segment {train} seg-goal)" in problem


def test_crossover_goals_are_other_tracks_pairwise_different() -> None:
    for seed in range(20):
        problem = make_problem(10, 10, seed=seed, layout="crossover")
        assert len(re.findall(r" - segment", problem)) == 39 and len(re.findall(r" - switch", problem)) == 25
        goals = dict(re.findall(r"\(head-segment train(\d+) seg-hor(\d+)[ab]\)", problem.split("(:goal")[1]))
        assert len(goals) == 10 and len(set(goals.values())) == 10
        assert all(own != goal for own, goal in goals.items())
        assert all(6 <= int(n) <= 50 for n in re.findall(r"\(= \(train-length train\d+\) (\d+)\)", problem))
        assert "visited-segment" not in problem


@pytest.mark.parametrize("layout", LAYOUTS)
def test_layouts_parse_strict(layout: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(make_problem(4, 3, seed=1, layout=layout))
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-n", "6", "-t", "4", "-s", "5", "-l", "crossover"]) == 0
    assert capsys.readouterr().out == make_problem(6, 4, seed=5, layout="crossover")
    with pytest.raises(ValueError, match="num_tracks"):
        make_problem(3, 2)
    with pytest.raises(ValueError, match="num_trains"):
        make_problem(4, 5)
    with pytest.raises(ValueError, match="layout"):
        make_problem(4, 2, layout="ring")
