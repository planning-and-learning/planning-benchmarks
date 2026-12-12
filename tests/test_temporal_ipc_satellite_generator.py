import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.satellite import generator
from pypddl_datasets.generators.temporal.ipc.satellite.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain.pddl" if variant == "time" else f"domain_{variant}.pddl")
    problem = make_problem(4, 3, 4, 4, 15, seed=1, variant=variant)
    assert problem == make_problem(4, 3, 4, 4, 15, seed=1, variant=variant)
    assert problem == problem.lower()
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")


def test_slew_and_calibration_times() -> None:
    problem = make_problem(3, 3, 3, 3, 30, seed=2)
    assert problem == make_problem(3, 3, 3, 3, 30, seed=2, variant="time_ipc2004")
    directions = re.findall(r"(\S+) - direction", problem)
    slews = {(a, b): v for a, b, v in re.findall(r"\(= \(slew_time (\S+) (\S+)\) ([\d.]+)\)", problem)}
    assert len(slews) == len(directions) * (len(directions) - 1)
    assert all(slews[b, a] == v and 0 <= float(v) < 100 and "e" not in v for (a, b), v in slews.items())
    calibration = re.findall(r"\(= \(calibration_time (\S+ \S+)\) ([\d.]+)\)", problem)
    assert [pair for pair, _ in calibration] == re.findall(r"\(calibration_target (\S+ \S+)\)", problem)
    assert problem.rstrip().endswith("(:metric minimize (total-time))\n)")
    simple = make_problem(3, 3, 3, 3, 30, seed=2, variant="simple_time")
    assert "slew_time" not in simple and "(:metric minimize (total-time))" in simple


@pytest.mark.parametrize("variant", ["time_windows", "complex_time_windows"])
def test_time_windows(variant: str) -> None:
    problem = make_problem(5, 3, 5, 5, 40, seed=3, variant=variant)
    goal = problem.split("(:goal", 1)[1]
    images = re.findall(r"\(sent_image (\S+ \S+)\)", goal)
    assert "have_image" not in goal and len(images) > 4
    assert [pair for pair, _ in re.findall(r"\(= \(send_time (\S+ \S+)\) ([\d.]+)\)", problem)] == images
    opens = re.findall(r"\(at ([\d.]+) \((?:visible|active) (\S+) (satellite\d+)\)\)", problem)
    closes = re.findall(r"\(at ([\d.]+) \(not \((?:visible|active) (\S+) (satellite\d+)\)\)\)", problem)
    assert [(f"{float(t) + 80.04:.2f}", a, s) for t, a, s in opens] == closes
    windows = {(t, a) for t, a, _ in opens}
    assert len(windows) == -(-len(images) // 4)
    owners = {a for _, a in windows}
    assert re.findall(r"\(available (\S+)\)", problem) == sorted(owners, key=lambda a: int(re.sub(r"\D", "", a)))
    if variant == "time_windows":
        assert all(a.startswith("antenna") for a in owners) and len(owners) <= len(windows)
        assert "image-utility" not in problem and "(data " not in problem
    else:
        assert len(owners) == len(windows)
        utilities = re.findall(r"\(= \(image-utility (\S+ \S+) (\S+)\) ([\d.]+)\)", problem)
        assert len(utilities) == len(images) * len(windows) and all(0 < float(u) <= 40 for *_, u in utilities)
        assert all(1 <= int(d) <= 100 for d in re.findall(r"\(= \(data \S+ \S+\) (\d+)\)", problem))
        assert "(= (data-stored) 0)" in problem and "(= (overall-image-utility) 0)" in problem
        metric = r"\(:metric minimize \(- \(\* \d+ \(total-time\)\) \(\* \d+ \(overall-image-utility\)\)\)\)"
        assert re.search(metric, problem)


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    argv = ["--num-satellites", "2", "--num-modes", "3", "--num-targets", "3", "--num-observations", "6"]
    assert main([*argv, "--seed", "5", "--variant", "time_windows"]) == 0
    assert capsys.readouterr().out == make_problem(2, 3, 3, 3, 6, seed=5, variant="time_windows")
    with pytest.raises(ValueError, match="num_satellites"):
        make_problem(0, 3, 3, 3, 6)
    with pytest.raises(ValueError, match="num_modes"):
        make_problem(1, 3, True, 3, 6)
    with pytest.raises(ValueError, match="variant"):
        make_problem(1, 3, 3, 3, 6, variant="numeric")
