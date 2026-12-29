<p align="center">
  <img src="assets/logo.svg" width="112" height="112" alt="llms-lint logo">
</p>

# llms-lint

Check developer and AI agent documentation against a local checkout. **llms-lint** flags missing paths, outdated CLI examples, and unknown code symbols. It also estimates token usage and finds paragraphs repeated across documents.

Written in Blood. Runs offline as a single native executable. On Linux, it needs only the system C library.

## Build and run

From the project root, build with anomalyco/blood and Clang 16 or newer. Tested with Blood 0.0.26 (be87d287) on Linux arm64. If Blood warns about the Clang 23.1.5 vectorization bug, set BLOOD_CC to a patched compiler.

```sh
blood build -o llms-lint
./llms-lint .
```

Example findings:

```text
README.md:5  [dead-path]  old.md (Path not found relative to document or repository root)
README.md:8  [dead-flag]  --old (Unknown flag for atlas)
README.md:10  [dead-symbol]  Mod::parse (Identifier not found in source)
```

## Choose what to check

Pass a repository directory as the positional argument. It defaults to the current directory. By default, llms-lint checks:

- README.md, AGENTS.md, llms.txt, and llms-full.txt at the repository root
- AGENTS.md and SKILL.md at any depth

The scan respects .gitignore and skips .git, node_modules, target, dist, build, and .venv directories. Use `--docs` to **replace** the defaults with a comma-separated list of paths or globs. Quote the list so your shell passes it through unchanged. Empty entries and patterns starting with a dash are rejected. Prefix a dash-leading filename with ./ to treat it as a path.

```sh
./llms-lint --strict --docs 'README.md,openspec/specs/**/*.md'
./llms-lint --max-tokens 8000 --dup-threshold 0.30 .
```

### Import CLI help without running programs

As of 0.2.0, `--bin name=FILE` reads a saved help file instead of launching a program. **Migration:** replace the old executable path with a plain UTF-8 text file. Capture help separately from a trusted installation, or use a reviewed snapshot in CI.

```sh
./llms-lint --help > llms-lint-help.txt
./llms-lint --bin llms-lint=llms-lint-help.txt .
```

Relative file paths resolve from your working directory, not the scanned repository. Repeat `--bin` to load more files. Each file supplements only its named command. Missing, empty, binary, or executable files cause exit code 2. Refresh snapshots when the CLI changes.

## Interpret findings

| Rule | Severity | What it means |
| --- | --- | --- |
| dead-path | Error | The target exists neither relative to the document nor at the repository root. |
| dead-flag | Error | A local command uses an unrecognized flag or subcommand. |
| dead-symbol | Error | The final identifier in a code reference does not appear in the source index. |
| bloat | Warning | The total exceeds `--max-tokens` (default 12000), or an introduction exceeds 500 characters without a path, command, or inline code. |
| dup | Warning | The fraction of eligible paragraphs repeated from one earlier document reaches `--dup-threshold` (default 0.25). |

**Token estimates.** The report labels estimates as *est. tokens*. It divides each document's byte count by four, rounds down, then sums the results. This is not a model-specific tokenizer.

**Duplication.** The root README comes first, followed by other documents in path order. The comparison lowercases text, collapses whitespace, and considers only paragraphs of at least 60 characters. A 25% match means one quarter of eligible paragraphs, not one quarter of tokens.

**Limitations.** The parser reads Markdown line by line. It can miss multiline links and commands after shell operators. Git branches, abbreviated paths, and future build outputs can look like missing files. Command names come from Blood, Cargo, and npm manifests, directories under apps, and explicit `--bin` entries. The shared source index can match another program's flag or miss dynamically generated flags. Symbol checks match words, including comments, without resolving types or exports.

## Use in CI

```sh
./llms-lint --json --strict .
```

A completed scan writes one JSON object to stdout. Check **docs_checked** as well as the exit code: a pattern matching no documents can produce a clean report.

| Exit code | Meaning |
| --- | --- |
| 0 | No errors and, in strict mode, no warnings. |
| 1 | At least one error, or a warning with `--strict`. |
| 2 | Invalid arguments, a filesystem error, or an invalid help file. |

Use `--no-color` or set NO_COLOR for plain text. Run `--help` for options or `--version` for the installed version.

## Test

Python 3 is only needed for the integration and smoke test scripts.

```sh
blood test
blood check
blood lint
blood build -o llms-lint
python3 tests/integration.py
python3 tests/smoke.py .
```

Pass another repository to the smoke test to check report consistency without requiring clean documentation.

[Pre-commit instructions for AI agents](skills/llms-lint/SKILL.md)

## License

[MIT](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md) for the adapted Blood glob matcher.
