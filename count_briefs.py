"""count_briefs — считает discovery-brief'ы в каталоге и печатает их число.

Бриф — это `*.md` (рекурсивно), чей frontmatter объявляет
`schema: discovery-brief` (GC-01 контракта). Валидность брифа не проверяется:
для этого есть gate_check.py.

Запуск: uv run count_briefs.py <dir>
Exit code: 0 — число напечатано, 2 — неверный вызов или <dir> не каталог.
"""

from __future__ import annotations

import sys
from pathlib import Path

from gate_check import split_frontmatter


def is_brief(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    try:
        meta, _ = split_frontmatter(text)
    except (ValueError, RecursionError):
        # PyYAML бросает их мимо yaml.YAMLError: невозможная дата
        # (`2026-02-30`) и слишком глубокая вложенность. Такой файл —
        # не бриф, как и файл с битым YAML.
        return False
    return meta is not None and meta.get("schema") == "discovery-brief"


def count_briefs(root: Path) -> int:
    return sum(1 for p in root.rglob("*.md") if p.is_file() and is_brief(p))


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: count_briefs.py <dir>", file=sys.stderr)
        return 2
    root = Path(argv[0])
    if not root.is_dir():
        print(f"count_briefs: не каталог: {root}", file=sys.stderr)
        return 2
    print(count_briefs(root))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
