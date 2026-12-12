import re
from pathlib import Path

import pytest
from pypddl.formalism import Parser, ParserOptions

from pypddl_datasets.generators.temporal.ipc.crew_planning import generator
from pypddl_datasets.generators.temporal.ipc.crew_planning.generator import main, make_problem


@pytest.mark.parametrize("crew,days,utilization", [(1, 1, 40), (2, 2, 80), (3, 3, 100), (5, 4, 60)])
def test_tasks_follow_the_ipc_structure(crew: int, days: int, utilization: int) -> None:
    for seed in range(10):
        problem = make_problem(crew, days, utilization, seed=seed)
        assert problem == make_problem(crew, days, utilization, seed=seed)
        goal = problem.split("(:goal", 1)[1]
        sleeps = re.findall(r"\(done_sleep c\d+ d(\d+)\)", goal)
        assert sleeps == [str(d) for _ in range(crew) for d in range(1, days + 1)]
        assert f"(initiated d{days + 1})" in goal and f"(next d{days} d{days + 1})" in problem
        assert 1 <= len(re.findall(r"\(unused e\d+\)", problem)) <= crew
        left = 0
        for day in range(1, days + 1):
            mcs = [f"(mcs_finished mcs{c} d{day})" in goal for c in range(1, crew + 1)]
            assert not any(not a and not b for a, b in zip(mcs, mcs[1:]))
            rpcm = f"(done_rpcm rpcm{day} d{day})" in goal
            change = f"(changed spaceshipfilter d{day})" in goal
            left += 525 * crew - 60 * sum(mcs) - 420 * rpcm - 60 * change
            payload = len(re.findall(rf"\(payload_act_completed pa{day}_\d+ d{day}\)", goal))
            assert payload == max(0, left * utilization // 6000)
            left -= 60 * payload


def test_strict_parse(tmp_path: Path) -> None:
    options = ParserOptions()
    options.strict = True
    (tmp_path / "p.pddl").write_text(make_problem(3, 3, 80, seed=1))
    Parser(Path(generator.__file__).with_name("domain.pddl"), options).parse_task(tmp_path / "p.pddl")


def test_cli_and_validation(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["-c", "2", "-d", "3", "-u", "60", "-s", "5"]) == 0
    assert capsys.readouterr().out == make_problem(2, 3, 60, seed=5)
    with pytest.raises(ValueError, match="num_days"):
        make_problem(1, 0, 40)
    with pytest.raises(ValueError, match="utilization"):
        make_problem(1, 1, True)
