# llms-lint 0.1.0 acceptance report

Linux arm64, Apple M1 Max, Blood 0.0.26. The **1,191,424-byte** executable requires only the system C library and dynamic loader. During the initial build, Blood warned about a potential vectorization bug in Clang 23.1.5. The tests passed on this machine. Rebuild with a patched Clang before distributing the binary.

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

All 12 Blood tests and 8 integration tests passed. Both check and lint passed. The self-check returned 0. Strict mode also passed on the README and all four OpenSpec documents.

## Fixtures

Each run used a separate repository generated from the templates in tests with the .in suffix removed. The reported times are individual measurements, not averages. They exclude process startup and output.

```text
checked 1 docs against 3 files in 0.10 ms (20 est. tokens, exit 0)

AGENTS.md:3  [bloat]  intro (Introduction has 501 characters without a path, command or inline code)
AGENTS.md:5  [dup]  README.md (50% repeated paragraphs (154 est. tokens))
README.md:5  [dead-path]  old.md (Path not found relative to document or repository root)
README.md:8  [dead-flag]  --old (Unknown flag for atlas)
README.md:10  [dead-symbol]  Mod::parse (Identifier not found in source)

checked 2 docs against 4 files in 0.16 ms (211 est. tokens, exit 1)
```

## Real repositories

Output of ./llms-lint --no-color for tskview, followed by quiet-md. No full local checkout of anomalyco/blood was available.

```text
README.md:25  [dead-path]  design.md (Path not found relative to document or repository root)
README.md:25  [dead-path]  proposal.md (Path not found relative to document or repository root)
README.md:25  [dead-path]  tasks.md (Path not found relative to document or repository root)
README.md:61  [dead-path]  build/tskview (Path not found relative to document or repository root)

checked 1 docs against 183 files in 5.55 ms (4433 est. tokens, exit 1)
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

These findings need review. In tskview, OpenSpec filenames omit the change directory, and the build produces build/tskview. In quiet-md, origin/main refers to a branch and Quiet.md may refer to the application. After the first run, the checker was updated to skip home-relative paths and patterns containing ellipses.

Other limitations include line-based Markdown parsing, partial handling of shell quoting and pipelines, and a shared literal index that does not distinguish subcommands. Symbol lookup matches text without resolving names. Token estimates use byte counts, and duplicate detection compares normalized paragraphs rather than meaning.
