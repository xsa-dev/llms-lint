# Tasks

## 1. Toolchain and CLI

- [x] 1.1 Read the local Blood skill, check blood --version and review the bfd/bgrep examples at the corresponding tag. Document the verified version and build commands in README.md.
- [x] 1.2 Create package.blood and src/main.blood with the options from the specification. Verify help, version, defaults and exit code 2 for invalid arguments and an inaccessible directory.

## 2. Scanning and markup

- [x] 2.1 Implement src/scan.blood and the tests/good and tests/broken templates. Use blood test to check document selection, overlapping patterns, nested .gitignore files and all excluded directories.
- [x] 2.2 Build indexes of paths, programs, literals and words. Use fixtures to verify that Markdown cannot validate its own references and that names from apps and manifests are found.
- [x] 2.3 Support repeated --bin options. Use test programs to verify separate help indexes, exit code 2 on failure and no program execution by default. Document the trust boundary in the README.
- [x] 2.4 Implement src/markdown.blood. Test all five code block languages, line continuations, CRLF, multibyte Unicode text, malformed UTF-8, unmatched delimiters and physical line numbers.

## 3. Rules

- [x] 3.1 Implement dead-path in src/checks.blood. Test both search bases, query strings, anchors, URLs, mailto and templates with positive and negative examples.
- [x] 3.2 Add dead-flag and dead-symbol. Test short flags, values supplied with an equals sign, standard options, unknown subcommands, word boundaries and exceptions.
- [x] 3.3 Add bloat and dup. Test the 59/60 and 500/501 boundaries, the budget, 25%, a zero denominator, source selection and exclusion of self-matches. Document the heuristics in the README.

## 4. Reporting and integration

- [x] 4.1 Implement deduplication, timing, text output and JSON output in src/report.blood and main. Verify JSON with an independent parser, check escaping and summary counts and confirm that --json, --no-color and NO_COLOR suppress ANSI escape sequences.
- [x] 4.2 Add a binary integration test in tests. Verify exit code 0 for the clean fixture and 1 for the broken fixture, exact line numbers for all five labels, a null line for aggregate findings, warnings with and without --strict and exit code 2 for input errors.
- [x] 4.3 Add sample output to the README and create skills/llms-lint/SKILL.md with instructions for checking before committing and fixing findings. Run the documented commands on a fixture.
- [x] 4.4 Run blood test, blood check, blood lint and blood build -o llms-lint. Run ./llms-lint . expecting exit code 0 and run the integration suite against the built binary.
- [x] 4.5 Add a smoke test that takes a path to a real repository and run it on 1–2 local projects, preferably including anomalyco/blood. Include output, false positives, commands, binary size, fixture runtime and limitations in the report.
