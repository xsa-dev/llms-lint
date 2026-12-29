# Design

## Context

This is a new repository. Before writing code, you must reread the local skills/blood/SKILL.md (~/.jcode/skills/blood/SKILL.md in this environment), run blood --version and verify the API using blood guide and blood map. Verified baseline: anomalyco/blood 0.0.26 (#be87d287), Linux arm64. Do not use the jkindrix/blood documentation.

In the source at tag v0.0.26, bfd uses @derive(cli.Command) for argument parsing and bgrep uses walk.Options for traversal. Before building, check apps/bfd/main.blood, apps/bfd/walk.blood, apps/bgrep/main.blood and apps/bgrep/package.blood against the compiler version. Use the .blood extension and recognize .bl in documentation.

## Goals / Non-Goals

**Goals:** a single native binary with no external interpreter, predictable results, a single tree traversal and no writes to the project being checked.

**Non-Goals:** full CommonMark support, running examples, ASTs for every language, checking web links, exact model-specific tokenization and automatic fixes.

## Decisions

1. **Capability boundaries.** src/main.blood parses options, measures elapsed time with a monotonic clock, wires modules together and selects the exit code. Use needs / fails / provide and keep process access out of the parser. For an explicit --bin, treat cmd as an executable name or path and pass --help as a separate argument without a shell. Never pass arguments taken from Markdown. Treat a failed help invocation as a configuration error with exit code 2. Warn users that they must trust the program itself.
2. **Index instead of rereading.** src/scan.blood uses the walk package and its ignore rules, including nested .gitignore files. Do not follow symlinks to directories. Count unique regular files remaining after exclusions in files_indexed. Store file and directory paths, program names and sets of identifiers and literals. On an index miss, also check whether the target exists on disk to account for ignored files inside the root. Exclude documents and binary data from the text index. Start with Blood and Cargo manifests, package.json and apps/* directories. Support Blood, Rust, JS/TS, Python, Go and shell sources. Share the static literal index but keep additions from help output separate by program name.
3. **Events with source locations.** src/markdown.blood reads lines and distinguishes prose, inline code and fences. When joining lines, it preserves each argument's physical line number. It separates headings from the introduction and replaces malformed sequences with U+FFFD after counting the original bytes. Unlike a single regex, tracking fence state prevents parsing links inside code.
4. **Independent rules.** src/checks.blood classifies each inline snippet as a command first, then a path, then a symbol. Path extensions: .blood, .bl, .rs, .ts, .js, .py, .go, .md, .txt, .toml, .json, .yaml, .yml, .sh. Split a long flag from its value at the first equals sign. Store a finding key (file, line, rule, target) so distinct flags on the same line remain visible.
5. **Asymmetric duplication.** Process the root README.md first, then the remaining documents in lexicographic order by relative path. Update the inverted index mapping normalized block → previous documents after processing each document. Each occurrence in the current document contributes at most one match per source. Choose the first source in a tie. Compare against the threshold before rounding and display the percentage and the document's estimated token count. Count characters by code point and estimate tokens by byte count. This costs less than pairwise substring searches and does not count repetition within a single file as cross-document duplication.
6. **One report.** src/report.blood sorts findings by path, line, rule and target. Generate text and JSON from the same structure using std.json for JSON output, without manual JSON escaping. Aggregate findings have no source line. Do not print a partial report on startup failure.

## Risks / Trade-offs

- A shared index may mistake another program's flag or a mention in a comment for an implementation → document this limitation in the README and test on a real repository.
- Dotted names are ambiguous and dynamic flags may not appear in source code → test exceptions and support explicitly requested help output.
- Large trees consume memory → discard full source contents after indexing, measure runtime and binary size and avoid promising a fixed speed.
- Broken fixtures containing AGENTS.md may interfere with self-checks → expand templates with the .in suffix into a temporary directory outside the project and do not exempt tests from the general rules.
