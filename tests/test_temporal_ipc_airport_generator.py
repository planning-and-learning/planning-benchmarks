import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.airport import generator
from pypddl_datasets.generators.temporal.ipc.airport.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    name = "domain_time_windows.pddl" if variant == "time_windows" else "domain.pddl"
    domain = Path(generator.__file__).with_name(name)
    problem = make_problem(4, 11, seed=1, variant=variant, num_gates=30, num_runways=2, num_taxiways=383)
    assert problem == make_problem(4, 11, seed=1, variant=variant, num_gates=30, num_runways=2, num_taxiways=383)
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")


@pytest.mark.parametrize(
    "inbound,outbound,gates,runways,taxiways", [(1, 1, 1, 1, 8), (2, 2, 4, 1, 29), (3, 8, 30, 2, 383)]
)
def test_planes_segments_and_goals(inbound: int, outbound: int, gates: int, runways: int, taxiways: int) -> None:
    problem = make_problem(inbound, outbound, seed=3, num_gates=gates, num_runways=runways, num_taxiways=taxiways)
    segments = problem.split("direction", 1)[1].split("- segment", 1)[0].split()
    assert len(segments) == 7 * runways + taxiways + 2 * gates
    at = dict(re.findall(r"\(at-segment (\w+) (\w+)\)", problem))
    assert len(at) == inbound + outbound and len(set(at.values())) == len(at)
    assert set(re.findall(r"\(occupied (\w+)\)", problem)) == set(at.values())
    blocked = re.findall(r"\(blocked (\w+) (\w+)\)", problem)
    assert len(blocked) == len({s for s, _ in blocked}) and all((at[a], a) in blocked for a in at)
    parked = re.findall(r"\(is-parked (airplane_in\d+) (g\d+)\)", problem)
    assert len(parked) == inbound == problem.count("(is-moving ") and len({g for _, g in parked}) == inbound
    airborne = re.findall(r"\(airborne (airplane_out\d+) rw(\d+)_a\)", problem)
    assert len(airborne) == outbound == problem.count("(is-pushing ") == problem.count("(can-pushback ") // 2
    assert all(at[a].startswith("g") for a, _ in airborne) and all(1 <= int(r) <= runways for _, r in airborne)
    assert problem.count("(is-start-runway ") == 2 * runways and "(at " not in problem


def test_time_windows_block_a_runway() -> None:
    problem = make_problem(1, 1, seed=2, variant="time_windows", num_landings=3)
    starts = [int(t) for t in re.findall(r"\(at (\d+) \(blocked \w+ dummy_landing_airplane\)\)", problem)]
    ends = [int(t) for t in re.findall(r"\(at (\d+) \(not \(blocked \w+ dummy_landing_airplane\)\)\)", problem)]
    assert len(starts) == len(ends) == 3 * 7 and [e - s for s, e in zip(starts, ends)] == [30] * 21
    assert 5 <= starts[0] <= 250 and "dummy_landing_airplane - airplane" in problem


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-i", "1", "-o", "2", "-s", "5", "-v", "time_windows", "-g", "2", "-t", "10"]) == 0
    assert capsys.readouterr().out == make_problem(1, 2, seed=5, variant="time_windows", num_gates=2, num_taxiways=10)
    with pytest.raises(ValueError, match="num_inbound \\+ num_outbound"):
        make_problem(0, 0)
    with pytest.raises(ValueError, match="num_gates"):
        make_problem(5, 1, num_gates=4)
    with pytest.raises(ValueError, match="num_taxiways"):
        make_problem(1, 1, num_gates=4, num_taxiways=3)
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 1, variant="strips")
