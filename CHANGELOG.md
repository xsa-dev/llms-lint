# Changelog

## 0.2.0

- **Breaking:** `--bin name=FILE` imports saved UTF-8 help. The linter no longer starts subprocesses. Replace executable paths with help snapshots.

- Traverse directories through the standard filesystem service without granting native calls to dependencies. Retain the pure pattern-matching routines from Blood under the MIT license.
- Add regression tests for nested ignore files, glob patterns, escaped characters, and symbolic links.

## 0.1.0

Initial implementation of the offline documentation linter.

- Check local paths, command examples, and code references against repository files.
- Estimate token usage, flag long introductions, and identify repeated paragraphs across documents.
- Select documents with comma-separated globs and respect Git ignore rules.
- Optionally supplement static checks with help from explicitly trusted executables.
- Provide text and JSON reports, strict mode for CI, and separate exit codes for findings and invocation errors.
- Reject empty patterns and flags passed as document patterns instead of silently checking zero documents.
