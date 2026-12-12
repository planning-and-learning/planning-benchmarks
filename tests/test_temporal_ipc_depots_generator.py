import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.depots import generator
from pypddl_datasets.generators.temporal.ipc.depots.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain.pddl" if variant == "time" else f"domain_{variant}.pddl")
    problem = make_problem(1, 2, 2, 3, 3, 6, seed=1, variant=variant)
    assert problem == make_problem(1, 2, 2, 3, 3, 6, seed=1, variant=variant) == problem.lower()
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")
    assert "(:domain depot)" in problem and problem.endswith("(:metric minimize (total-time)))\n")
    assert ("(= (speed truck0)" in problem) == (variant == "time")


@pytest.mark.parametrize("max_weight", [1, 100])
def test_time_values_follow_depots_generator(max_weight: int) -> None:
    problem = make_problem(2, 3, 4, 2, 2, 20, seed=3, max_weight=max_weight)
    values = {(f, a): int(v) for f, a, v in re.findall(r"\(= \(([a-z]+) ([\w ]+)\) (\d+)\)", problem)}
    assert sorted(a for f, a in values if f == "speed") == [f"truck{i}" for i in range(4)]
    assert sorted(a for f, a in values if f == "power") == [f"hoist{i}" for i in range(5)]  # raised to one per place
    assert all(1 <= v <= 10 for (f, _), v in values.items() if f in ("speed", "power"))
    assert all(1 <= v <= max_weight for (f, _), v in values.items() if f == "weight")
    assert sum(f == "weight" for f, _ in values) == 20
    distances = {a: v for (f, a), v in values.items() if f == "distance"}
    assert len(distances) == 25 and all((v == 0) == (a.split()[0] == a.split()[1]) for a, v in distances.items())
    assert all(v <= 10 for v in distances.values())


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-e", "1", "-i", "2", "-t", "2", "-p", "3", "-u", "3", "-c", "4", "-s", "5", "-w", "1"]) == 0
    assert capsys.readouterr().out == make_problem(1, 2, 2, 3, 3, 4, seed=5, max_weight=1)
    with pytest.raises(ValueError, match="num_crates"):
        make_problem(1, 1, 1, 1, 1, 0)
    with pytest.raises(ValueError, match="max_weight"):
        make_problem(1, 1, 1, 1, 1, 1, max_weight=0)
    with pytest.raises(ValueError, match="num_trucks"):
        make_problem(1, 1, True, 1, 1, 1)
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 1, 1, 1, 1, 1, variant="strips")
