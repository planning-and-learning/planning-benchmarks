import math
import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.trucks import generator
from pypddl_datasets.generators.temporal.ipc.trucks.generator import VARIANTS, main, make_problem

DOMAIN_FILES = {"time": "domain.pddl", "constraints": "domain_constraints.pddl", "til": "domain_til.pddl"}


def test_time_structure() -> None:
    problem = make_problem(3, 5, 15, 4, seed=4)
    assert problem == make_problem(3, 5, 15, 4, seed=4)
    times = re.findall(r"\(= \(drive-time l(\d+) l(\d+)\) ([\d.]+)\)", problem)
    assert len(times) == 5 * 4 and all(0 < float(t) < 1000 * math.sqrt(2) for _, _, t in times)
    values = {(a, b): t for a, b, t in times}
    assert all(values[b, a] == t for (a, b), t in values.items())
    starts = dict(re.findall(r"\(at (package\d+) (l\d+)\)", problem))
    goals = re.findall(r"\(delivered (package\d+) (l\d+)\)", problem)
    assert len(goals) == 15 and all(starts[p] != loc for p, loc in goals)
    assert "within" not in problem and "deliverable" not in problem


def test_deadlines_agree_between_constraints_and_til() -> None:
    constraints = make_problem(2, 4, 12, 3, seed=7, variant="constraints")
    til = make_problem(2, 4, 12, 3, seed=7, variant="til")
    within = re.findall(r"\(within ([\d.]+) \(delivered (package\d+) (l\d+)\)\)", constraints)
    deadlines = re.findall(r"\(at ([\d.]+) \(not \(deliverable (package\d+) (l\d+)\)\)\)", til)
    assert within and within == deadlines
    assert len(re.findall(r"\(at-destination ", til)) == 12 - len(within)
    assert len(re.findall(r"\(delivered ", constraints.split("(:constraints", 1)[0])) == 12 - len(within)
    assert "(:requirements :constraints)" in constraints


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    for args in ((1, 3, 3, 2), (4, 6, 22, 5), (1, 2, 1, 1)):
        (tmp_path / "p.pddl").write_text(make_problem(*args, seed=2, variant=variant))
        Parser(Path(generator.__file__).with_name(DOMAIN_FILES[variant]), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-t", "1", "-l", "3", "-p", "5", "-a", "2", "-s", "5", "-v", "til"]) == 0
    assert capsys.readouterr().out == make_problem(1, 3, 5, 2, seed=5, variant="til")
    with pytest.raises(ValueError, match="num_locations"):
        make_problem(1, 1, 1, 1)
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 3, 3, 2, variant="strips")
