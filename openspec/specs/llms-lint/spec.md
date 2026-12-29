# llms-lint Specification

## Purpose

Help developers and agents spot outdated instructions and unnecessary context usage in local documentation before committing.

## Requirements

### Requirement: Document selection
The utility SHALL accept a single root PATH (defaulting to the current directory), respect .gitignore, and exclude the directories .git, node_modules, target, dist, build, and .venv. By default, it selects README.md, AGENTS.md, llms.txt, and llms-full.txt at the root and all AGENTS.md and SKILL.md files at any depth. The `--docs` option replaces this selection with a comma-separated list of paths or glob patterns relative to the root.

#### Scenario: Overlapping patterns
- **WHEN** the root AGENTS.md matches two patterns and .gitignore excludes a nested AGENTS.md
- **THEN** only the root file is checked, and only once

#### Scenario: Explicit list
- **WHEN** `--docs 'notes/*.md,guide.txt'` is specified
- **THEN** the root README.md is skipped and all matching documents that are not excluded are checked

### Requirement: Local paths
The utility SHALL report a dead-path error for a missing target of a Markdown link or a path-like inline code snippet (one containing a slash or a known extension). After stripping the query string and fragment, it is sufficient for the target to exist relative to either the document's directory or the root. Paths containing placeholders or wildcards, URLs, mailto links, and fragment-only links are excluded.

#### Scenario: Two base directories
- **WHEN** a link on line 4 of a nested document points to the missing file old.md?x=1#top and nearby links point to existing files at the root and alongside the document
- **THEN** the only dead-path error identifies old.md and line 4

#### Scenario: Exclusions
- **WHEN** a document contains only HTTP, HTTPS, and mailto links, a fragment-only link, and templates containing <path>, an asterisk, or curly braces
- **THEN** there are no findings

### Requirement: Command checks
The utility SHALL check inline commands and fenced bash, sh, shell, zsh, and console blocks for command names from manifests, apps/*, and `--bin`. An unknown first non-option argument or an unknown short or long flag triggers a dead-flag error. String literals in the source code are the default source of truth. The standard flags `--help`, `-h`, `--version`, and `-V` are skipped.

#### Scenario: Command continuation
- **WHEN** a command with a $ prompt on line 7 contains a known subcommand and continues after a backslash on line 8 with the unknown flag --old=1
- **THEN** a single error on line 8 names the flag --old without its value

#### Scenario: Subcommand and short flag
- **WHEN** a local command contains an unknown subcommand and an unknown short flag and an external command contains the same arguments
- **THEN** two errors are reported for the local command only

### Requirement: Offline help import
The utility SHALL operate without network access or child processes. Each repeatable `--bin name=FILE` imports saved UTF-8 help for one command, relative to the working directory unless an absolute path is given. Imports supplement the static index without executing programs.

#### Scenario: Invalid help source
- **WHEN** a missing, empty, executable, binary or malformed help file is supplied
- **THEN** the utility returns 2, writes a diagnostic to stderr and does not run the file

#### Scenario: Two programs
- **WHEN** two different names are specified and only the first program's help output lists an additional flag absent from the source code
- **THEN** the flag is valid only for the first name and statically known flags remain valid

### Requirement: Symbol checks
The utility SHALL report a dead-symbol error if the final identifier in an inline reference of the form ident(...), Mod::ident, or pkg.ident does not appear as a whole word in the source code. Numbers, URLs, paths, commands, and the examples foo() and bar() are excluded.

#### Scenario: Word boundary matching
- **WHEN** the source code contains only parse_new and inline code on line 9 mentions Mod::parse and pkg.parse_new
- **THEN** only Mod::parse triggers dead-symbol on line 9

### Requirement: Token budget and introduction
The utility SHALL estimate each document's token count by dividing its byte count by 4 and rounding down, and label the estimate as est. tokens in text output. A total above `--max-tokens` (default 12000) triggers one bloat warning. A separate bloat warning is issued if the first introductory paragraph exceeds 500 characters and contains no path, command, or code in backticks.

#### Scenario: Budget boundary
- **WHEN** two files of 203 bytes each are checked with a limit of 100 and then 99
- **THEN** the total is 100 and only the second run exceeds the limit

#### Scenario: Long prose
- **WHEN** a 501-character introduction without examples begins on line 3 after a heading
- **THEN** the warning points to line 3 and disappears when inline code is added

### Requirement: Cross-document duplication
The utility SHALL compare paragraphs after trimming leading and trailing whitespace, collapsing whitespace, and converting text to lowercase. For each document, the ratio is the number of eligible paragraphs that also appear in a particular earlier document divided by the number of eligible paragraphs in the current document. Only blocks of at least 60 characters qualify. If the ratio is positive and at least `--dup-threshold` (default 0.25), a dup warning is issued for the best match.

#### Scenario: A quarter of the paragraphs are duplicates
- **WHEN** one of four eligible paragraphs in AGENTS.md repeats a paragraph from README.md with differences in case and whitespace
- **THEN** dup reports the first line of the duplicate, README.md, and 25%, but no warning is issued at a threshold of 0.26

#### Scenario: No eligible blocks
- **WHEN** all paragraphs are shorter than 60 characters and the threshold is zero
- **THEN** no dup warning is issued

### Requirement: Report format
The utility SHALL print compact lines containing the file, 1-based line number, rule, target, and explanation, followed by the document and file counts, elapsed time in milliseconds, and exit code. Either `--no-color` or NO_COLOR disables ANSI escape sequences. With `--json`, stdout contains exactly one JSON object without ANSI escape sequences. Each unique combination of file, line, rule, and target is reported only once.

#### Scenario: CI contract
- **WHEN** a run with `--json` finds the same error more than once on the same line
- **THEN** the object contains version, root, docs_checked, files_indexed, elapsed_ms, summary, and findings
- **AND** summary contains errors=1, warnings, and est_tokens_total, and the sole entry in findings contains file, line, rule, severity (error or warn), target, and message
- **AND** when the total exceeds the budget, file is a single period and line is null

#### Scenario: Malformed markup
- **WHEN** a document contains invalid UTF-8 bytes and unclosed backticks
- **THEN** the process does not crash, the remaining documents are checked, and the JSON remains valid

### Requirement: Exit codes
The utility SHALL return 0 if there are no errors, 1 for rule errors or warnings with `--strict`, and 2 for invalid arguments or an inaccessible root. `--help` and `--version` print help and version information respectively and exit with code 0 without traversing files.

#### Scenario: Strict mode
- **WHEN** only warnings are found
- **THEN** a normal run returns 0 and a strict run returns 1 without changing severity

#### Scenario: Invalid input
- **WHEN** a negative budget, a nonnumeric threshold, a threshold outside [0,1], an invalid --bin argument, or an inaccessible root is supplied
- **THEN** the utility returns 2 with a diagnostic on stderr
