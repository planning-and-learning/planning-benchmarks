import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.openstacks import generator
from pypddl_datasets.generators.temporal.ipc.openstacks.generator import VARIANTS, main, make_problem

DOMAIN_FILES = {
    "time": "domain.pddl",
    "metric_time": "domain_metric_time.pddl",
    "adl": "domain_adl.pddl",
    "adl_numeric": "domain_adl_numeric.pddl",
}


@pytest.mark.parametrize("variant", VARIANTS)
def test_structure_per_variant(variant: str) -> None:
    problem = make_problem(12, 15, 20, seed=3, variant=variant)
    assert problem == make_problem(12, 15, 20, seed=3, variant=variant)
    unit = 12 if variant in ("time", "metric_time") else 10
    times = [int(t) for t in re.findall(r"\(= \(make-time p\d+\) (\d+)\)", problem)]
    assert len(times) == 15 and all(t % unit == 0 and unit <= t <= 10 * unit for t in times)
    assert len(re.findall(r"\(waiting o\d+\)", problem)) == 12 == len(re.findall(r"\(shipped o\d+\)", problem))
    stacks = re.search(r"\(stacks-avail n(\d+)\)", problem)
    assert (stacks is not None) == (variant in ("time", "adl"))
    if stacks:
        rule = 10 if variant == "time" else 12 - 1 - 1
        assert int(stacks.group(1)) >= rule and f"(next-count n{int(stacks.group(1)) - 1} " in problem
    if variant == "metric_time":
        weight = re.search(r"\(:metric minimize \(\+ \(\* ([\d.]+) \(max-in-use\)\) \(total-time\)\)\)", problem)
        assert weight and 9 <= float(weight.group(1)) <= 60 and "(= (max-in-use) 0)" in problem
    else:
        assert "(:metric minimize (total-time))" in problem
    assert ("(= (max-stacks) " in problem) == (variant == "adl_numeric")


def test_default_stacks_follow_ipc_rule() -> None:
    # sparse matrices need few stacks: the IPC rule is kept
    assert "(stacks-avail n30)" in make_problem(34, 34, 5, seed=1, variant="adl")
    assert "(stacks-avail n5)" in make_problem(10, 10, 5, seed=1, num_stacks=5)


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(make_problem(6, 8, 30, seed=2, variant=variant))
    Parser(Path(generator.__file__).with_name(DOMAIN_FILES[variant]), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-o", "5", "-p", "6", "-d", "30", "-s", "5", "-v", "metric_time"]) == 0
    assert capsys.readouterr().out == make_problem(5, 6, 30, seed=5, variant="metric_time")
    with pytest.raises(ValueError, match="num_orders"):
        make_problem(0, 1, 10)
    with pytest.raises(ValueError, match="num_stacks"):
        make_problem(3, 3, 10, num_stacks=0)
    with pytest.raises(ValueError, match="variant"):
        make_problem(3, 3, 10, variant="strips")
    with pytest.raises(ValueError, match="density"):
        make_problem(3, 3, 101)
