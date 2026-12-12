import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.storage import generator
from pypddl_datasets.generators.temporal.ipc.storage.generator import main, make_problem


def test_time_wraps_classical_storage() -> None:
    problem = make_problem(8, 3, 16, 2, seed=4)
    assert problem == make_problem(8, 3, 16, 2, seed=4)
    assert "(:domain storage-time)" in problem and problem.endswith("(:metric minimize (total-time))\n)\n")
    assert len(re.findall(r"\(in crate\d+ depot\d+\)", problem.split("(:goal", 1)[1])) == 8


@pytest.mark.parametrize("level", [1, 2, 3])
def test_constraints_levels(level: int) -> None:
    problem = make_problem(7, 4, 20, 4, seed=level, variant="constraints", level=level)
    objects = problem.split("(:init", 1)[0]
    assert "(:domain storage-timeconstraints)" in problem and "loadarea" not in objects
    assert "(:goal (and))" in problem
    # 7 crates: compatible groups {0..3} and {4..6}, both directions
    assert len(re.findall(r"\(compatible ", problem)) == 2 * (6 + 3)
    assert "(compatible crate3 crate4)" not in problem
    assert ("sometime-before" in problem) == (level >= 2) and ("(within " in problem) == (level >= 2)
    assert ("at-most-once" in problem) == (level == 3) and ("always-within 3.5" in problem) == (level == 3)


@pytest.mark.parametrize(
    "args,domain",
    [
        ((8, 3, 16, 2), "domain.pddl"),
        ((1, 1, 5, 1), "domain_constraints.pddl"),
        ((10, 5, 27, 5), "domain_constraints.pddl"),
    ],
)
def test_variants_parse_strict(args: tuple[int, int, int, int], domain: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    variant = "time" if domain == "domain.pddl" else "constraints"
    (tmp_path / "p.pddl").write_text(make_problem(*args, seed=2, variant=variant))
    Parser(Path(generator.__file__).with_name(domain), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-c", "3", "-n", "2", "-a", "10", "-d", "2", "-s", "5", "-v", "constraints", "--level", "2"]) == 0
    assert capsys.readouterr().out == make_problem(3, 2, 10, 2, seed=5, variant="constraints", level=2)
    with pytest.raises(ValueError, match="num_hoists"):
        make_problem(3, 0, 6)
    with pytest.raises(ValueError, match="variant"):
        make_problem(3, 1, 6, variant="adl")
    with pytest.raises(ValueError, match="level"):
        make_problem(3, 1, 6, variant="constraints", level=4)
