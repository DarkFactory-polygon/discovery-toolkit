"""count_briefs.py: подсчёт discovery-brief'ов в каталоге и CLI-контракт main()."""

from pathlib import Path

import pytest

from count_briefs import count_briefs, main

BRIEF = "---\nschema: discovery-brief\ntitle: x\n---\n\nbody\n"


def write(path: Path, content: str | bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")
    return path


# --- что считается брифом -------------------------------------------------


def test_brief_in_root_is_counted(tmp_path):
    write(tmp_path / "a.md", BRIEF)
    assert count_briefs(tmp_path) == 1


def test_brief_in_nested_directory_is_counted(tmp_path):
    write(tmp_path / "a.md", BRIEF)
    write(tmp_path / "sub" / "deeper" / "b.md", BRIEF)
    assert count_briefs(tmp_path) == 2


def test_empty_directory_counts_zero(tmp_path):
    assert count_briefs(tmp_path) == 0


# --- что брифом не считается ------------------------------------------------


def _other_schema(root: Path) -> None:
    write(root / "other.md", "---\nschema: something-else\n---\n\nbody\n")


def _no_frontmatter(root: Path) -> None:
    write(root / "plain.md", "# just markdown\n\nschema: discovery-brief\n")


def _broken_yaml(root: Path) -> None:
    write(root / "broken.md", "---\nschema: [discovery-brief\n---\n\nbody\n")


def _not_utf8(root: Path) -> None:
    write(root / "latin1.md", BRIEF.encode("utf-8") + b"\xff\xfe\xfa\n")


def _wrong_extension(root: Path) -> None:
    write(root / "brief.txt", BRIEF)
    write(root / "brief.md.bak", BRIEF)


def _directory_named_md(root: Path) -> None:
    (root / "x.md").mkdir()


@pytest.mark.parametrize(
    "make",
    [
        _other_schema,
        _no_frontmatter,
        _broken_yaml,
        _not_utf8,
        _wrong_extension,
        _directory_named_md,
    ],
    ids=lambda f: f.__name__.lstrip("_"),
)
def test_non_brief_is_not_counted(tmp_path, make):
    make(tmp_path)
    assert count_briefs(tmp_path) == 0
    # рядом с настоящим брифом счёт ровно 1 — не-бриф не ломает подсчёт
    write(tmp_path / "real.md", BRIEF)
    assert count_briefs(tmp_path) == 1


# --- CLI: main() ------------------------------------------------------------


def test_main_prints_only_count_and_returns_0(tmp_path, capsys):
    write(tmp_path / "a.md", BRIEF)
    write(tmp_path / "nested" / "b.md", BRIEF)
    write(tmp_path / "c.md", "no frontmatter\n")
    assert main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == "2\n"


def test_main_on_empty_dir_prints_zero(tmp_path, capsys):
    assert main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == "0\n"


def test_main_without_args_returns_2(capsys):
    assert main([]) == 2
    assert capsys.readouterr().out == ""


def test_main_with_two_args_returns_2(tmp_path, capsys):
    a = tmp_path / "a"
    b = tmp_path / "b"
    a.mkdir()
    b.mkdir()
    assert main([str(a), str(b)]) == 2
    assert capsys.readouterr().out == ""


def test_main_with_file_path_returns_2(tmp_path, capsys):
    brief = write(tmp_path / "a.md", BRIEF)
    assert main([str(brief)]) == 2
    assert capsys.readouterr().out == ""
