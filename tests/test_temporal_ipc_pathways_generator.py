import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.pathways import generator
from pypddl_datasets.generators.temporal.ipc.pathways.generator import main, make_problem


def test_parse_strict(tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    for reactions, goals, initial in ((12, 1, 3), (204, 17, 19)):
        (tmp_path / "p.pddl").write_text(make_problem(reactions, goals, initial, seed=1))
        Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_metric_time_encoding() -> None:
    problem = make_problem(204, 17, 19, seed=2)  # seed 2 has a catalysed self-association
    assert problem == make_problem(204, 17, 19, seed=2)
    assert "(:domain pathways-metrictime)" in problem and "self" not in problem
    assert problem.rstrip().endswith("(:metric minimize (+ (* 25 (- (num-subs) 19)) (total-time)))\n)")
    assert problem.count("(>= (+ (available") == 17
    selfs = re.findall(r"\(catalyzed-association-reaction (\S+) \1 (\S+)\)", problem)
    assert selfs
    for x, c in selfs:
        needs = re.findall(rf"\(= \(need-for-catalyzed-association {x} {x} {c}\) (\d)\)", problem)
        assert len(needs) == 2 and all(1 <= int(n) <= 4 for n in needs)
    durations = [float(d) for d in re.findall(r"\(= \(duration-\S+-reaction [^)]*\) ([\d.]+)\)", problem)]
    assert durations and all(0.8 <= d <= 4.6 for d in durations)


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-R", "24", "-G", "2", "-L", "3", "-s", "5"]) == 0
    assert capsys.readouterr().out == make_problem(24, 2, 3, seed=5)
    with pytest.raises(ValueError, match="num_initial"):
        make_problem(12, 1, 0)
