import math
import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.elevators import generator
from pypddl_datasets.generators.temporal.ipc.elevators.generator import VARIANTS, main, make_problem


def test_travel_times_follow_generate_pddl() -> None:
    problem = make_problem(3, 8, 39, seed=2, fast_capacity=6, slow_capacity=4)
    assert problem == make_problem(3, 8, 39, seed=2, fast_capacity=6, slow_capacity=4)
    assert "(:domain elevators-time)" in problem and "total-cost" not in problem
    for kind, i, j, time in re.findall(r"\(= \(travel-(fast|slow) n(\d+) n(\d+)\) (\d+)\)", problem):
        d = int(j) - int(i)
        assert int(time) == (4 + math.ceil(2 * math.sqrt(d / 0.2)) if kind == "fast" else 4 + 8 * d)
    assert set(re.findall(r"travel-fast n(\d+) n(\d+)", problem)) == {
        (str(i), str(j)) for i in range(0, 25, 4) for j in range(i + 4, 25, 4)
    }
    assert len(re.findall(r"\(can-hold fast0 n\d+\)", problem)) == 6
    assert len(re.findall(r"\(passenger-at p\d+ n\d+\)", problem)) == 2 * 39


def test_numeric_variant_has_the_same_task_with_numeric_capacities() -> None:
    strips = make_problem(2, 4, 6, seed=3)
    numeric = make_problem(2, 4, 6, seed=3, variant="numeric")
    assert "(:domain elevators-time-numeric)" in numeric and " - floor" in numeric and "count" not in numeric
    assert "(next " not in numeric and "can-hold" not in numeric
    assert "(= (passengers fast0) 0)" in numeric and "(= (capacity fast0) 3)" in numeric
    assert "(= (capacity slow1-0) 2)" in numeric
    for fact in ("lift-at", "passenger-at", "reachable-floor", "travel-slow", "travel-fast"):
        assert re.findall(rf"{fact} .*", re.sub(r"\bn(\d+)\b", r"f\1", strips)) == re.findall(rf"{fact} .*", numeric)


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain.pddl" if variant == "strips" else f"domain_{variant}.pddl")
    (tmp_path / "p.pddl").write_text(make_problem(2, 8, 10, seed=1, variant=variant))
    Parser(domain, options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2", "4", "5", "-s", "5", "-v", "numeric"]) == 0
    assert capsys.readouterr().out == make_problem(2, 4, 5, seed=5, variant="numeric")
    with pytest.raises(ValueError, match="variant"):
        make_problem(2, 4, 5, variant="adl")
    with pytest.raises(ValueError, match="num_passengers"):
        make_problem(2, 4, 0)
