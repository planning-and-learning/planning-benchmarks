import importlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast

import pooch
import pytest
from pypddl.formalism import Parser, ParserOptions

import pypddl_datasets
from pypddl_datasets import COMPOSITE_TO_REQUIREMENTS, CompositeRequirements, Requirement
from pypddl_datasets.generators.classical.ipc.blocks_3.generator import make_problem as make_blocks_3_problem
from pypddl_datasets.generators.classical.ipc.blocks_4.generator import make_problem as make_blocks_4_problem
from pypddl_datasets.scripts.extract_requirements import generate
from pypddl_datasets.scripts.large_files import main as large_files
from pypddl_datasets.suites import SUITES
from pypddl_datasets.validation.layout import large_file_errors
from pypddl_datasets.validation.suites import main as validate_suites

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = REPO_ROOT / "data"


def test_suites_configuration() -> None:
    # one implementation, two harnesses: per-PR via pytest, release-time via the umbrella
    assert validate_suites(["--root", str(DATA_ROOT)]) == 0


def test_blocksworld_goals_include_stack_boundaries() -> None:
    goal = make_blocks_3_problem(1, 0).split("(:goal", 1)[1]
    assert "(on-table b1)" in goal and "(clear b1)" in goal
    # blocks_4 defaults to the IPC single-tower goal; the full goal state is opt-in
    goal = make_blocks_4_problem(1, 0, goal="full").split("(:goal", 1)[1]
    assert "(ontable b1)" in goal and "(clear b1)" in goal


GENERATORS = REPO_ROOT / "src/pypddl_datasets/generators/classical"
AUTOSCALE_DOMAINS = sorted(p.name for p in (GENERATORS / "autoscale").iterdir() if (p / "generator.py").is_file())


AGILE = DATA_ROOT / "classical/autoscale-benchmarks-main/21.11-agile-strips"
# No public generator, or task-specific domains: no supported generator package.
AGILE_WITHOUT_GENERATOR = {
    "airport",
    "openstacks",
    "organic-synthesis-split",
    "parcprinter",
    "pathways",
}


def test_autoscale_covers_every_agile_domain_with_a_generator() -> None:
    agile = {p.name for p in AGILE.iterdir() if p.is_dir()} - AGILE_WITHOUT_GENERATOR
    assert {d.replace("_", "-") for d in AUTOSCALE_DOMAINS} == agile


@pytest.mark.parametrize("domain", AUTOSCALE_DOMAINS)
def test_autoscale_generator_uses_autoscale_domain_file(domain: str) -> None:
    importlib.import_module(f"pypddl_datasets.generators.classical.autoscale.{domain}.generator")
    ours = GENERATORS / "autoscale" / domain / "domain.pddl"
    agile = AGILE / domain.replace("_", "-") / "domain.pddl"
    assert ours.read_text(encoding="utf-8") == lower_pddl(agile.read_text(encoding="utf-8"))


def test_val_parses_data_network_and_floortile(tmp_path: Path) -> None:
    validator = shutil.which("Validate") or shutil.which("validate")
    if validator is None:
        pytest.skip("VAL is not installed")
    domains = [
        *DATA_ROOT.glob("classical/**/data-network*/domain.pddl"),
        *GENERATORS.glob("*/data_network/domain.pddl"),
    ]
    tasks = [(domain, AGILE / "data-network/p01.pddl") for domain in domains]
    tasks.extend(
        (problem.with_name("domain.pddl"), problem)
        for problem in (DATA_ROOT / "classical/autoscale-benchmarks-main").glob("*/floortile/p*.pddl")
    )
    plan = tmp_path / "empty.plan"
    plan.write_text("", encoding="utf-8")
    for domain, problem in tasks:
        result = subprocess.run(
            [validator, "-v", "-a", str(domain), str(problem), str(plan)],
            capture_output=True, text=True, check=False, timeout=10,
        )
        # Empty plans need not solve these tasks; reaching execution proves parsing and type checking passed.
        assert result.returncode in (0, 1) and "Plan executed successfully" in result.stdout, (
            domain, problem, result.stdout, result.stderr
        )


# Generators without their own test file: one small task each must be lowercase
# and parse strictly against the package's domain.pddl.
SMOKE_CASES: dict[str, tuple[object, ...]] = {
    "barman": (2, 3, 3, 1),
    "blocks_3": (4, 1),
    "blocks_4": (4, 1),
    "childsnack": (3, 2, 0.5, 1.2, 1),
    "delivery": (3, 2, 1),
    "driverlog": (3, 2, 3, 2, 1),
    "ferry": (3, 3, 1),
    "floortile": (3, 3, 2, 1),
    "goldminer": (3, 4, 1),
    "grid": (4, 4, 1, 2, 2, 1.0, 1),
    "hiking": (2, 2, 4, 1),
    "misc/hiking_binary": (2, 3, 4, 1),
    "logistics": (2, 3, 3, 1, 1),
    "miconic": (3, 3, 1),
    "nomystery": (4, 3, 1.5, 25, 1.5, 1),
    "rovers": (2, 5, 2, 2, 3, 1),
    "satellite": (2, 3, 3, 4, 3, 1),
    "schedule": (3,),
    "spanner": (2, 2, 3, 1),
    "tpp": (2, 2, 2, 1, 2, 1),
    "visitall": (3, 3, 1.0, 0, 1),
    "woodworking": (3, 2, 1.0, 1),
}


@pytest.mark.parametrize("domain", sorted(SMOKE_CASES))
def test_untested_ipc_generator_output_parses(domain: str, tmp_path: Path) -> None:
    package = domain if "/" in domain else f"ipc/{domain}"
    module = importlib.import_module(f"pypddl_datasets.generators.classical.{package.replace('/', '.')}.generator")
    problem: str = module.make_problem(*SMOKE_CASES[domain])
    assert problem == problem.lower()
    (tmp_path / "p.pddl").write_text(problem, encoding="utf-8")
    options = ParserOptions()
    options.strict = True
    Parser(GENERATORS / package / "domain.pddl", options).parse_task(tmp_path / "p.pddl")


def lower_pddl(text: str) -> str:
    """Lowercase PDDL but keep ';' comments verbatim (they carry license notices)."""
    lines = text.splitlines(keepends=True)
    return "".join(
        line[: line.find(";")].lower() + line[line.find(";") :] if ";" in line else line.lower() for line in lines
    )


NUMERIC = REPO_ROOT / "src/pypddl_datasets/generators/numeric/ipc"
NUMERIC_REFERENCES = sorted(
    p for year in ("ipc2023", "ipc2026") for p in (DATA_ROOT / "numeric" / year).iterdir() if p.is_dir()
)


def numeric_package(reference: Path) -> str:
    name = reference.name.removesuffix("-opt").removesuffix("-sat").replace("-", "_")
    return "game_2048" if name == "2048" else name


@pytest.mark.parametrize("reference", NUMERIC_REFERENCES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_numeric_generator_uses_reference_domain_file(reference: Path) -> None:
    package = NUMERIC / numeric_package(reference)
    importlib.import_module(f"pypddl_datasets.generators.numeric.ipc.{package.name}.generator")
    (domain,) = reference.glob("*domain*.pddl")

    # opt/sat and 2023/2026 copies differ only in comments and layout; compare the PDDL itself
    def pddl(text: str) -> str:
        return " ".join(re.sub(r";[^\n]*", "", text).lower().split())

    assert pddl((package / "domain.pddl").read_text(encoding="utf-8")) == pddl(domain.read_text(encoding="utf-8"))


TEMPORAL = REPO_ROOT / "src/pypddl_datasets/generators/temporal/ipc"


def _pddl(text: str) -> str:
    """The PDDL of a file without comments, case or layout."""
    return " ".join(re.sub(r";[^\n]*", "", text).lower().split())


def test_temporal_generators_cover_every_single_domain_set() -> None:
    # every temporal IPC set with one domain file for all its tasks has a generator shipping that file
    ours = {_pddl(p.read_text(encoding="utf-8")) for p in TEMPORAL.glob("*/domain*.pddl")}
    missing = [
        f"{s.parent.name}/{s.name}"
        for s in sorted((DATA_ROOT / "temporal").glob("ipc*/*"))
        if len(domains := list(s.glob("*domain*.pddl"))) == 1
        and _pddl(domains[0].read_text(encoding="utf-8")) not in ours
    ]
    assert not missing, missing


def test_generator_domain_files_are_lowercase() -> None:
    for path in [*GENERATORS.glob("*/*/domain*.pddl"), *NUMERIC.glob("*/domain*.pddl"), *TEMPORAL.glob("*/domain*.pddl")]:
        text = path.read_text(encoding="utf-8")
        assert text == lower_pddl(text), path


def test_blocksworld_uniform_state_counts() -> None:
    expected = [1, 1, 3, 13, 73, 501, 4_051, 37_633, 394_353]
    for domain in ("blocks_3", "blocks_4"):
        module = importlib.import_module(f"pypddl_datasets.generators.classical.ipc.{domain}.generator")
        # the exact state counts are the private core of the uniform sampler
        assert [row[0] for row in module.completion_counts(8)] == expected


def _package(data_root: Path, archive: Path) -> str:
    """Run the packaging module and return the printed sha256."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pypddl_datasets.scripts.package_data",
            "--data-root",
            str(data_root),
            "--output",
            str(archive),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.rsplit("sha256:", 1)[1].strip()


def test_package_and_fetch_round_trip(tmp_path: Path) -> None:
    archive = tmp_path / "assets" / "data.tar.gz"
    sha = _package(DATA_ROOT / "classical" / "tests", archive)
    # byte-reproducible: repackaging yields the identical hash
    assert _package(DATA_ROOT / "classical" / "tests", tmp_path / "again.tar.gz") == sha

    downloads = pooch.create(
        path=tmp_path / "cache", base_url="https://example.invalid/", registry={"data.tar.gz": f"sha256:{sha}"}
    )
    downloads.fetch(
        "data.tar.gz",
        processor=pooch.Untar(extract_dir="data"),
        downloader=lambda url, output, _: shutil.copy(archive, output),
    )

    fetched = tmp_path / "cache" / "data" / "gripper"
    original = DATA_ROOT / "classical/tests/gripper"
    assert {f.name for f in fetched.iterdir()} == {f.name for f in original.iterdir()}
    for f in original.iterdir():
        assert (fetched / f.name).read_bytes() == f.read_bytes()


@pytest.fixture
def local_data(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYPDDL_DATASETS_DATA", str(DATA_ROOT))


@pytest.mark.usefixtures("local_data")
def test_fetch_domain_rejects_unknown_name() -> None:
    with pytest.raises(KeyError):
        pypddl_datasets.fetch_domain("classical/no-such-collection/no-such-domain")
    with pytest.raises(KeyError):
        pypddl_datasets.fetch_suite("no-such-suite")


@pytest.mark.usefixtures("local_data")
def test_fetch_domain_local_data_override() -> None:
    domain = pypddl_datasets.fetch_domain("classical/tests/gripper")
    assert domain.path == DATA_ROOT / "classical/tests/gripper"
    assert [t.task_path.name for t in domain.tasks] == ["test-1.pddl"]
    assert domain.tasks[0].domain_path == domain.path / "domain.pddl"
    assert domain.tasks[0].path == domain.path
    with pytest.raises(KeyError):
        pypddl_datasets.fetch_domain("classical/tests/no-such-domain")


@pytest.mark.parametrize(
    ("domain", "task", "expected_domain_file"),
    [
        # shared domain.pddl
        ("classical/tests/gripper", "test-1.pddl", "domain.pddl"),
        # per-instance domain files, three naming conventions
        ("classical/downward-benchmarks/airport", "p01-airport1-p1.pddl", "p01-domain.pddl"),
        ("classical/downward-benchmarks/openstacks-strips", "p01.pddl", "domain_p01.pddl"),
        ("classical/htg-domains/genome-edit-distance", "d-1-2-original.pddl", "d-1-2-original-domain.pddl"),
        # numeric collection, shared domain.pddl
        ("numeric/ipc2026/2048", "pfile10.pddl", "domain.pddl"),
    ],
)
@pytest.mark.usefixtures("local_data")
def test_task_pairing(domain: str, task: str, expected_domain_file: str) -> None:
    fetched = pypddl_datasets.fetch_task(f"{domain}/{task}")
    assert fetched.path == DATA_ROOT / domain
    assert fetched.task_path == DATA_ROOT / domain / task
    assert fetched.domain_path.name == expected_domain_file
    assert fetched.domain_path.is_file()


@pytest.mark.usefixtures("local_data")
def test_fetch_task_accepts_bare_name_and_rejects_unknown() -> None:
    by_bare_name = pypddl_datasets.fetch_task("numeric/ipc2026/2048/pfile10.pddl")
    assert by_bare_name.task_path.name == "pfile10.pddl"
    with pytest.raises(KeyError):
        pypddl_datasets.fetch_task("classical/tests/gripper/no-such-task.pddl")
    with pytest.raises(KeyError):
        pypddl_datasets.fetch_task("classical/no-such-domain/task.pddl")


@pytest.mark.usefixtures("local_data")
def test_fetch_suite_test_entries_are_single_task_domains() -> None:
    suite = pypddl_datasets.fetch_suite("pushworld-test")
    assert suite.path == DATA_ROOT
    assert len(suite.domains) == len(SUITES["pushworld-test"])
    for fetched in suite.domains:
        assert len(fetched.tasks) == 1
        assert fetched.tasks[0].domain_path.is_file()
        assert fetched.tasks[0].task_path.is_file()


@pytest.mark.usefixtures("local_data")
def test_data_root() -> None:
    assert pypddl_datasets.data_root() == DATA_ROOT
    assert (pypddl_datasets.data_root() / "classical/tests/gripper/domain.pddl").is_file()


@pytest.mark.usefixtures("local_data")
def test_task_display_names() -> None:
    tasks = [t for d in pypddl_datasets.fetch_suite("htg-test").domains for t in d.tasks]
    assert len(tasks) == len(SUITES["htg-test"])
    labyrinth = next(t for t in tasks if t.domain == "classical-htg-domains-labyrinth")
    assert labyrinth.problem == labyrinth.task_path.name
    numeric = pypddl_datasets.fetch_task("numeric/ipc2026/2048/pfile10.pddl")
    assert numeric.domain == "numeric-ipc2026-2048"
    assert numeric.problem == "pfile10.pddl"


def test_task_domain_is_lab_safe_and_unique() -> None:
    # "/" would break lab run dirs/report keys; flattening with "-" must
    # remain collision-free across all domains.
    names = pypddl_datasets.list_domains()
    flattened = {name.replace("/", "-") for name in names}
    assert len(flattened) == len(names)
    assert all("/" not in flat for flat in flattened)


@pytest.mark.usefixtures("local_data")
def test_export_suite_materializes_tree(tmp_path: Path) -> None:
    exported = pypddl_datasets.export_suite("tests-classical", tmp_path)
    assert (tmp_path / "classical/tests/gripper/domain.pddl").is_file()
    assert len(exported) == len(SUITES["tests-classical"])


def test_requirement_queries() -> None:
    R = pypddl_datasets.Requirement
    assert pypddl_datasets.domain_requirements("classical/tests/gripper") == {R.STRIPS}
    # the data is strict-clean: declarations are atomic and exact (no :adl anywhere)
    assert R.CONDITIONAL_EFFECTS in pypddl_datasets.domain_requirements("classical/downward-benchmarks/miconic-fulladl")

    # supported: capability ceiling over explicit requirements
    supported = [
        R.STRIPS,
        R.TYPING,
        R.NEGATIVE_PRECONDITIONS,
        R.DISJUNCTIVE_PRECONDITIONS,
        R.EQUALITY,
        R.EXISTENTIAL_PRECONDITIONS,
        R.UNIVERSAL_PRECONDITIONS,
        R.CONDITIONAL_EFFECTS,
    ]
    assert "classical/downward-benchmarks/miconic-fulladl" in pypddl_datasets.find_domains(supported=supported)
    strips_only = pypddl_datasets.find_domains(supported=[R.STRIPS])
    assert "classical/tests/gripper" in strips_only
    assert "classical/downward-benchmarks/miconic-fulladl" not in strips_only

    # requires: feature floor
    assert "classical/downward-benchmarks/miconic-fulladl" in pypddl_datasets.find_domains(
        requires=[R.CONDITIONAL_EFFECTS]
    )

    # suite scoping and find_suites
    scoped = pypddl_datasets.find_domains(suite="ipc-satisficing-adl", supported=supported)
    assert set(scoped) <= {e.partition(":")[0] for e in SUITES["ipc-satisficing-adl"]}
    assert "tests-classical" not in pypddl_datasets.find_suites(supported=[R.STRIPS])
    assert "cnot-synthesis" in pypddl_datasets.find_suites(requires=[R.TYPING])

    # strings are coerced; typos raise instead of silently filtering
    assert pypddl_datasets.find_domains(supported=[":strips"]) == strips_only
    with pytest.raises(ValueError):
        pypddl_datasets.find_domains(supported=[":stripss"])


def test_task_requirements() -> None:
    R = pypddl_datasets.Requirement
    assert pypddl_datasets.task_requirements("classical/tests/gripper/test-1.pddl") == {R.STRIPS}
    # per-task precision: the positional GED encoding needs conditional effects, original does not
    assert R.CONDITIONAL_EFFECTS in pypddl_datasets.task_requirements(
        "classical/htg-domains/genome-edit-distance/d-1-2-positional.pddl"
    )
    assert R.CONDITIONAL_EFFECTS not in pypddl_datasets.task_requirements(
        "classical/htg-domains/genome-edit-distance/d-1-2-original.pddl"
    )
    # bare-name lookup for nested layouts, KeyError on unknown
    assert pypddl_datasets.task_requirements("numeric/ipc2026/2048/pfile10.pddl")
    with pytest.raises(KeyError):
        pypddl_datasets.task_requirements("classical/tests/gripper/no-such.pddl")


def test_competition_families_requirements() -> None:
    R = pypddl_datasets.Requirement
    assert R.NON_DETERMINISTIC in pypddl_datasets.domain_requirements("nondeterministic/ipc2008/faults")
    assert R.PROBABILISTIC_EFFECTS in pypddl_datasets.domain_requirements("probabilistic/ippc2008/sysadmin-slp")
    assert R.REWARDS in pypddl_datasets.domain_requirements("probabilistic/ippc2004/bx-pc")
    assert R.DURATIVE_ACTIONS in pypddl_datasets.domain_requirements("temporal/ipc2011/parking-temporal-satisficing")
    assert R.CONSTRAINTS in pypddl_datasets.domain_requirements("temporal/ipc2006/storage-time-constraints")
    nondeterministic = set(pypddl_datasets.find_suites(requires=[R.NON_DETERMINISTIC]))
    assert {"ipc2008-nondeterministic", "tests-nondeterministic"} <= nondeterministic
    # one task per domain in each family's tests collection
    for family in ("temporal", "probabilistic", "nondeterministic"):
        assert len(pypddl_datasets.find_tasks(suite=f"tests-{family}")) == len(SUITES[f"tests-{family}"])


def test_composites_resolve_to_explicit_requirements() -> None:
    # CompositeRequirements documents the aggregates; each must map to explicit
    # Requirements, and none may ever appear in the (strict-clean) metadata.
    for composite in CompositeRequirements:
        atoms = COMPOSITE_TO_REQUIREMENTS[composite]
        assert atoms and all(isinstance(atom, Requirement) for atom in atoms)

    composite_tokens = {c.value for c in CompositeRequirements}
    for filename in ("requirements.tasks.json", "requirements.domains.json", "requirements.suites.json"):
        text = (REPO_ROOT / "src/pypddl_datasets" / filename).read_text()
        assert not any(f'"{token}"' in text for token in composite_tokens), filename


def test_find_tasks_and_per_task_overrides() -> None:
    R = pypddl_datasets.Requirement
    # genome-edit-distance mixes encodings: only the positional tasks declare :adl
    tasks = pypddl_datasets.find_tasks(
        supported=[R.STRIPS, R.TYPING, R.EQUALITY, R.NEGATIVE_PRECONDITIONS, R.ACTION_COSTS]
    )
    ged = [t for t in tasks if "genome-edit-distance" in t]
    assert ged and all("positional" not in t for t in ged)
    # suite-scoped -test entries yield one task per domain
    smoke = pypddl_datasets.find_tasks(suite="pushworld-test")
    assert len(smoke) == len(SUITES["pushworld-test"])


@pytest.mark.usefixtures("local_data")
def test_fetch_suite_filters() -> None:
    R = pypddl_datasets.Requirement
    full = pypddl_datasets.fetch_suite("htg-test")
    strips_typed = pypddl_datasets.fetch_suite("htg-test", supported=[R.STRIPS, R.TYPING, R.ACTION_COSTS])
    assert 0 < len(strips_typed.domains) < len(full.domains)
    nothing = pypddl_datasets.fetch_suite("htg-test", requires=[R.DURATIVE_ACTIONS])
    assert nothing.domains == []


def test_large_file_pack_unpack_round_trip(tmp_path: Path) -> None:
    domain = tmp_path / "data" / "big"
    domain.mkdir(parents=True)
    content = b"(define (problem p) (:domain d))" * 70000  # ~2.2 MB
    (domain / "huge.pddl").write_bytes(content)
    (domain / "small.pddl").write_bytes(b"(define (problem q) (:domain d))")

    assert large_files(["pack", "--root", str(tmp_path / "data"), "--threshold-mb", "1"]) == 0
    twin = domain / "huge.pddl.gz"
    assert twin.is_file() and not (domain / "small.pddl.gz").exists()
    first = twin.read_bytes()
    assert large_files(["pack", "--root", str(tmp_path / "data"), "--threshold-mb", "1"]) == 0
    assert twin.read_bytes() == first  # idempotent and byte-reproducible

    ignore = (tmp_path / ".gitignore").read_text()
    assert "data/big/huge.pddl" in ignore and "small" not in ignore

    (domain / "huge.pddl").unlink()
    assert large_files(["unpack", "--root", str(tmp_path / "data")]) == 0
    assert (domain / "huge.pddl").read_bytes() == content


def test_layout_large_file_rules(tmp_path: Path) -> None:
    root = tmp_path / "data"
    domain = root / "big"
    domain.mkdir(parents=True)
    (tmp_path / ".git").mkdir()
    (domain / "huge.pddl").write_bytes(b"x" * (51 * 1024 * 1024))
    (domain / "domain.pddl").write_bytes(b"(define (domain d))")

    oversized = large_file_errors(root)
    assert any("exceeds the large-file threshold" in e for e in oversized)

    large_files(["pack", "--root", str(root)])
    assert not large_file_errors(root)

    (domain / "huge.pddl").unlink()
    missing = large_file_errors(root)
    assert any("not materialized" in e for e in missing)

    large_files(["unpack", "--root", str(root)])
    (tmp_path / ".gitignore").write_text("")
    unignored = large_file_errors(root)
    assert any("missing from the managed .gitignore block" in e for e in unignored)


def test_requirements_metadata_is_fresh() -> None:
    for filename, generated in generate(DATA_ROOT).items():
        committed = cast("object", json.loads((REPO_ROOT / "src/pypddl_datasets" / filename).read_text()))
        assert (
            generated == committed
        ), f"{filename} is stale; regenerate with pypddl_datasets.scripts.extract_requirements"
