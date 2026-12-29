"""CLI gate_check.main(): коды выхода, вывод и флаг --quiet."""

import re
from pathlib import Path

import pytest

from gate_check import main

FIXTURES = Path(__file__).parent / "fixtures"
GOOD = str(FIXTURES / "customer_good.md")
BAD = str(FIXTURES / "bad_gc06_untraced_fr.md")

VERDICT = re.compile(r"^(?P<name>[\w.-]+): (?P<verdict>PASS|FAIL) \(\d+ errors, \d+ warnings\)$")


def verdicts(out: str) -> list[tuple[str, str]]:
    """(имя файла, вердикт) для каждой итоговой строки вывода."""
    return [
        (m["name"], m["verdict"])
        for line in out.splitlines()
        if (m := VERDICT.match(line))
    ]


def test_good_file_passes(capsys):
    code = main([GOOD])
    captured = capsys.readouterr()
    out = captured.out
    assert captured.err == ""
    assert code == 0
    assert verdicts(out) == [("customer_good.md", "PASS")]
    assert "FAIL" not in out


def test_bad_file_fails_with_finding(capsys):
    code = main([BAD])
    captured = capsys.readouterr()
    out = captured.out
    assert captured.err == ""
    assert code == 1
    lines = out.splitlines()
    assert any(
        line.startswith("bad_gc06_untraced_fr.md: GC-06 ") for line in lines
    ), out
    assert verdicts(out) == [("bad_gc06_untraced_fr.md", "FAIL")]


@pytest.mark.parametrize(
    "argv",
    [["--quiet", BAD], [BAD, "--quiet"]],
    ids=["quiet-before", "quiet-after"],
)
def test_quiet_prints_only_verdict(capsys, argv):
    code = main(argv)
    captured = capsys.readouterr()
    out = captured.out
    assert captured.err == ""
    assert code == 1
    lines = out.splitlines()
    assert len(lines) == 1, out
    assert verdicts(out) == [("bad_gc06_untraced_fr.md", "FAIL")]
    assert "GC-06" not in out


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (
            [GOOD, BAD],
            [("customer_good.md", "PASS"), ("bad_gc06_untraced_fr.md", "FAIL")],
        ),
        (
            [BAD, GOOD],
            [("bad_gc06_untraced_fr.md", "FAIL"), ("customer_good.md", "PASS")],
        ),
    ],
    ids=["good-then-bad", "bad-then-good"],
)
def test_mixed_files_fail_with_one_verdict_each(capsys, argv, expected):
    code = main(argv)
    captured = capsys.readouterr()
    out = captured.out
    assert captured.err == ""
    assert code == 1
    assert verdicts(out) == expected


@pytest.mark.parametrize("argv", [[], ["--quiet"]], ids=["no-args", "quiet-only"])
def test_no_paths_prints_usage_and_returns_2(capsys, argv):
    code = main(argv)
    captured = capsys.readouterr()
    out = captured.out
    assert captured.err == ""
    assert code == 2
    assert "Запуск: uv run gate_check.py" in out
    assert verdicts(out) == []
