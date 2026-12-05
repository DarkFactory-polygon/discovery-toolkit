# CLAUDE.md

Методология discovery-интервью (шаблоны, скилл, контракт brief); исполняемый
runtime живёт в соседнем репо `discovery`.

## Repo scope & boundaries

- **Этот репо:** `discovery-toolkit`, remote `git@github.com:DarkFactory-polygon/discovery-toolkit.git`.
- **Соседи (READ-ONLY reference):** остальные репозитории проекта — их код не
  редактировать. Набор репозиториев проекта ведёт devtools (DF-002 D1:
  `release-manifest.toml`); рукописные списки соседей в CLAUDE.md не ведём — они дрейфуют.
- **Канон имени репо = имя каталога после обычного `git clone`** (`spec-runner`, `steward`).
- Нужна правка у соседа → **стоп**: заведи там issue (см. «Incoming requests»
  ниже), не трогай его файлы.
- Кросс-репные контракты — **вендорить пиненой копией внутрь**, не ссылаться наружу.

## Git workflow (у репо есть remote)

- Ветка `<type>/<slug>` → push → `gh pr create`. **Прямые коммиты в `master`
  запрещены**, как и локальный мерж ветки в `master` в обход PR.
- **Ревью PR — терминальный прогон от ai-prosto** (дефолт с 2026-08-28):
  `sh ../devtools/review-pr.sh <repo> <pr> --dry-run`, затем без `--dry-run` — вердикт публикуется
  PR-ревью. Находки отрабатывать как обычно: валидное — фикс-коммитом,
  невалидное — ответить с обоснованием, не применять вслепую. CI-гейт
  codex-review (где есть) — advisory-фолбэк по лейблу `codex-review`, его
  красноту/зависание не перегонять. **Copilot по умолчанию не запрашивать** —
  только по явной просьбе владельца.
- **Мерж — агент по умолчанию** (ADR-ECO-011 «DarkFactory», ратифицирован 2026-08-30):
  при approve ревью-контура и зелёных обязательных проверках PR мержит агент и сам
  выполняет хвост чистки ниже. Мерж — **только от профиля ai-prosto**:
  `GH_CONFIG_DIR=~/.config/review gh pr merge`, и перед ним сверить логин
  (`GH_CONFIG_DIR=~/.config/review gh api user --jq .login` → `ai-prosto`). Голый
  `gh pr merge` уйдёт от основного аккаунта и запишет агентский мерж человеческим,
  обнулив `merged_by` — наблюдаемый различитель agent/human
  (аудит `gh pr list --json mergedBy`).
  Request-changes или неприбывшее включённое ревью = `unknown` ⇒ мерж не выполняется,
  PR остаётся человеку. Человеческий мерж — opt-in: строка `Мерж: человек` в этой
  секции (здесь НЕ объявлена) либо `merge_policy` экосистемного конфига. Объявление
  прогона (`merge_authority: human`, ADR-ECO-008 D5) — третий, самый узкий уровень:
  прогон может ужесточить политику до человеческого мержа, ослабить репо-оверрайд —
  нет. **Всегда человеку, без переопределения:** PR по authority-root путям
  (ADR-ECO-004 I2) и PR без предъявленного evidence базового слоя.
- После мержа (кем бы то ни было): `git switch master && git pull --ff-only`, затем удалить
  влитую ветку в **обеих половинах**: локально `git branch -d <ветка>` (после squash-мержа
  `-d` откажется — сверить, что `git diff master <ветка>` пуст, и удалить
  `git branch -D <ветка>`) и на origin
  `git push origin --delete <ветка>`, если GitHub не удалил сам; затем `git fetch --prune`.
- Никогда не делать force-push в общие ветки; не трогать другие репо (см. scope выше).

## Incoming requests (inbox)

At the start of work check the inbox: `gh issue list --label inbox --state open`.
An issue with the `inbox` label is a request from a neighbouring repo, **not** yet a plan item.
To accept = create an item in `TODO.md` with the given `slug:`; if you accepted it under a different
name — fix the `slug:` in the issue body.
To decline = `gh issue close --reason "not planned"`.
If work is needed in a neighbouring repo — do not edit it: open an issue there
(`slug:` + `from:` + prose). The rule: DF-006 in `darkfactory-vault`
(`decisions/DF-006-cross-repo-issue-inbox.md`).

An outgoing wait is the second half of the same ritual: "waiting for a neighbour" exists
**only** as a `TODO.md` checkbox with `@blocked_by:todo://<repo>/<id>` (transitionally —
`<repo>#<number>`); session memory, notes and handoff docs are merely a mirror. A
PF-BLOCKER-STALE finding for this repo = "the wait has been delivered — act or re-point the tag".

## Paths outside this repository

Code in this repository never reads or resolves a path outside it (DF-021 D1 in
`darkfactory-vault`). Cross-repo contracts are vendored as a pinned copy inside, not
referenced outwards; the pin names the producing repository of the project.
