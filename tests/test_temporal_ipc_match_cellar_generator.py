import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.match_cellar import generator
from pypddl_datasets.generators.temporal.ipc.match_cellar.generator import main, make_problem

DATA = Path(__file__).resolve().parents[1] / "data/temporal"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\(problem \S+\)", "", text.lower())).strip()


@pytest.mark.parametrize("year", ["ipc2011", "ipc2014"])
def test_match_cellar_reproduces_ipc_tasks(year: str) -> None:
    for task in (DATA / year / "match-cellar-temporal-satisficing").glob("instance-*.pddl"):
        text = task.read_text()
        matches, fuses = len(set(re.findall(r"match\d+", text))), len(set(re.findall(r"fuse\d+", text)))
        assert norm(make_problem(matches, fuses)) == norm(text), task


def test_match_cellar_parses_strictly(tmp_path: Path) -> None:
    (tmp_path / "p.pddl").write_text(make_problem(3, 6))
    options = ParserOptions()
    options.strict = True
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_match_cellar_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-m", "2", "-f", "5"]) == 0
    assert capsys.readouterr().out == make_problem(2, 5)
    with pytest.raises(ValueError, match="num_fuses"):
        make_problem(1, 0)
