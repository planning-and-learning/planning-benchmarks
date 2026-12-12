import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.umts import generator
from pypddl_datasets.generators.temporal.ipc.umts.generator import VARIANTS, main, make_problem


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_parse_strict(variant: str, tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    domain = Path(generator.__file__).with_name("domain_flaw.pddl" if "flaw" in variant else "domain.pddl")
    problem = make_problem(4, seed=1, variant=variant)
    assert problem == make_problem(4, seed=1, variant=variant)
    (tmp_path / "p.pddl").write_text(problem)
    Parser(domain, options).parse_task(tmp_path / "p.pddl")


@pytest.mark.parametrize("goals", [1, 7, 10])
def test_values_and_goals_follow_ipc_ranges(goals: int) -> None:
    problem = make_problem(goals, seed=goals)
    assert re.findall(r"\(bs-ok a(\d+) m1 l\d+ ae\)", problem) == [str(a) for a in range(1, goals + 1)]
    values = {(f, args): int(v) for f, args, v in re.findall(r"\(= \(([\w-]+) ?([\w ]*)\) (\d+)\)", problem)}
    for a in range(1, 11):
        assert 171 <= values["time-rrc", f"a{a}"] <= 220 and 11 <= values["time-bs", f"a{a}"] <= 40
        assert 1 <= values["app-keyboard", f"a{a} m1"] <= 11 and 1 <= values["app-channels", f"a{a} m1"] <= 11
    assert 71 <= values["app-cpu", "a1 m1"] <= 90 and 119 <= values["list-pdu", "l1"] <= 138
    assert values["app-cpu", "a9 m1"] == values["app-cpu", "a10 m1"] == 10 and values["list-pdu", "l10"] == 256
    assert "(begin-init ae)" in problem and "(at " not in problem


def test_time_windows() -> None:
    tils = re.findall(r"\(at (\d+) ", make_problem(3, seed=1, variant="time_windows"))
    assert tils == ["70", "761", "1430", "2151"]
    assert re.findall(r"\(at (\d+) ", make_problem(10, seed=1, variant="flaw_time_windows"))[1] == "861"


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-g", "3", "-s", "5", "-v", "flaw"]) == 0
    assert capsys.readouterr().out == make_problem(3, seed=5, variant="flaw")
    with pytest.raises(ValueError, match="num_goals"):
        make_problem(11)
    with pytest.raises(ValueError, match="num_goals"):
        make_problem(True)
    with pytest.raises(ValueError, match="variant"):
        make_problem(3, variant="strips")
