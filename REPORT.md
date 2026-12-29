# Приёмка llms-lint 0.1.0

Linux arm64, Apple M1 Max, Blood 0.0.26. Размер бинарника **1 191 424 байта**. Из динамических библиотек нужен только системный runtime libc и загрузчик. При первой сборке Blood предупредил о возможной ошибке векторизации Clang 23.1.5. Тесты на этой машине прошли, для распространения рекомендуется пересборка исправленным Clang.

```sh
cd ~/Work/llms-lint
blood test
blood check
blood lint
blood build -o llms-lint
./llms-lint .
./llms-lint --json .
python3 tests/integration.py
python3 tests/smoke.py ../tskview
python3 tests/smoke.py ../Soft/quiet-md
```

12 тестов Blood, 8 интеграционных, check и lint прошли. Самопроверка завершилась с кодом 0. Проверка README и всех четырёх OpenSpec-документов с --strict тоже прошла.

## Фикстуры

Отдельные запуски на подготовленных шаблонах из tests, без суффикса .in. Время измерено самой программой, без старта процесса и печати. Это не средние значения.

```text
checked 1 docs against 3 files in 0.10 ms (20 est. tokens, exit 0)

AGENTS.md:3  [bloat]  intro (Introduction has 501 characters without a path, command or inline code)
AGENTS.md:5  [dup]  README.md (50% repeated paragraphs (154 est. tokens))
README.md:5  [dead-path]  old.md (Path not found relative to document or repository root)
README.md:8  [dead-flag]  --old (Unknown flag for atlas)
README.md:10  [dead-symbol]  Mod::parse (Identifier not found in source)

checked 2 docs against 4 files in 0.16 ms (211 est. tokens, exit 1)
```

## Реальные репозитории

Вывод ./llms-lint --no-color для tskview, затем quiet-md. Полного локального checkout anomalyco/blood не обнаружено.

```text
README.md:25 dead-path design.md Path not found relative to document or repository root
README.md:25 dead-path proposal.md Path not found relative to document or repository root
README.md:25 dead-path tasks.md Path not found relative to document or repository root
README.md:61 dead-path build/tskview Path not found relative to document or repository root
README.md:25  [dead-path]  design.md (Path not found relative to document or repository root)
README.md:25  [dead-path]  proposal.md (Path not found relative to document or repository root)
README.md:25  [dead-path]  tasks.md (Path not found relative to document or repository root)
README.md:61  [dead-path]  build/tskview (Path not found relative to document or repository root)

checked 1 docs against 183 files in 5.55 ms (4433 est. tokens, exit 1)
AGENTS.md:18 dead-path fuzz_tests.rs Path not found relative to document or repository root
AGENTS.md:22 dead-path theme.rs Path not found relative to document or repository root
AGENTS.md:29 dead-path origin/main Path not found relative to document or repository root
AGENTS.md:37 dead-path target/quick Path not found relative to document or repository root
AGENTS.md:54 dead-path Quiet.md Path not found relative to document or repository root
AGENTS.md:57 dead-path compose.py Path not found relative to document or repository root
README.md:142 dead-path Quiet.md Path not found relative to document or repository root
skills/quiet-md/SKILL.md:54 dead-path Quiet.md/工作/周报 Path not found relative to document or repository root
skills/quiet-md/SKILL.md:140 dead-path .quiet/ Path not found relative to document or repository root
AGENTS.md:18  [dead-path]  fuzz_tests.rs (Path not found relative to document or repository root)
AGENTS.md:22  [dead-path]  theme.rs (Path not found relative to document or repository root)
AGENTS.md:29  [dead-path]  origin/main (Path not found relative to document or repository root)
AGENTS.md:37  [dead-path]  target/quick (Path not found relative to document or repository root)
AGENTS.md:54  [dead-path]  Quiet.md (Path not found relative to document or repository root)
AGENTS.md:57  [dead-path]  compose.py (Path not found relative to document or repository root)
README.md:142  [dead-path]  Quiet.md (Path not found relative to document or repository root)
skills/quiet-md/SKILL.md:54  [dead-path]  Quiet.md/工作/周报 (Path not found relative to document or repository root)
skills/quiet-md/SKILL.md:140  [dead-path]  .quiet/ (Path not found relative to document or repository root)

checked 3 docs against 2992 files in 178.90 ms (10517 est. tokens, exit 1)
```

Это кандидаты для проверки, а не доказанные ошибки. В tskview названия документов OpenSpec приведены без пути к конкретному изменению, а build/tskview создаётся при сборке. В quiet-md origin/main обозначает ветку, Quiet.md может быть названием приложения. Домашние пути и шаблоны с многоточиями исключены после первого прогона.

Другие ограничения: построчный Markdown, неполное понимание кавычек и конвейеров shell, общий статический индекс литералов без привязки к подкомандам, текстовый поиск символов без разрешения имён, оценка токенов по байтам и сравнение нормализованных абзацев без семантики.
