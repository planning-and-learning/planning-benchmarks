import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.classical.ipc.rovers.generator import make_problem as make_strips_problem
from pypddl_datasets.generators.temporal.ipc.rovers import generator
from pypddl_datasets.generators.temporal.ipc.rovers.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain.pddl" if variant == "time" else f"domain_{variant}.pddl")
    problem = make_problem(3, 8, 3, 3, 5, seed=1, variant=variant)
    assert problem == make_problem(3, 8, 3, 3, 5, seed=1, variant=variant)
    assert problem == problem.lower() and problem.rstrip().endswith("(:metric minimize (total-time))\n)")
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")


def test_time_adds_sun_energy_and_recharge_rates_to_the_strips_task() -> None:
    for seed in range(10):
        problem = make_problem(4, 12, 4, 4, 6, seed=seed)
        assert problem == make_problem(4, 12, 4, 4, 6, seed=seed, variant="metric_time")
        strips = make_strips_problem(4, 12, 4, 4, 6, seed=seed)
        facts = set(re.findall(r"\([^()]*\)", problem))
        assert set(re.findall(r"\([^()]*\)", strips)) <= facts
        assert re.findall(r"\(= \(energy (rover\d)\) 50\)", problem) == [f"rover{r}" for r in range(4)]
        assert all(11 <= int(rate) <= 20 for rate in re.findall(r"\(recharge-rate rover\d\) (\d+)\)", problem))
        sunny = set(re.findall(r"\(in_sun (waypoint\d+)\)", problem))
        for rover in range(4):
            assert sunny & set(re.findall(rf"\(can_traverse rover{rover} (waypoint\d+) ", problem))
    simple = make_problem(4, 12, 4, 4, 6, seed=3, variant="simple_time")
    assert "energy" not in simple and "in_sun" not in simple


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-r", "2", "-w", "6", "-o", "2", "-c", "2", "-g", "3", "-s", "5", "-v", "simple_time"]) == 0
    assert capsys.readouterr().out == make_problem(2, 6, 2, 2, 3, seed=5, variant="simple_time")
    with pytest.raises(ValueError, match="num_waypoints"):
        make_problem(1, 1, 1, 1, 1)
    with pytest.raises(ValueError, match="num_rovers"):
        make_problem(True, 4, 1, 1, 1)
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 4, 1, 1, 1, variant="numeric")
