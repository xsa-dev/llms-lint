# Changelog

## 0.1.0

Initial implementation of the offline documentation linter.

- Check local paths, command examples, and code references against repository files.
- Estimate token usage, flag long introductions, and identify repeated paragraphs across documents.
- Select documents with comma-separated globs and respect Git ignore rules.
- Optionally supplement static checks with help from explicitly trusted executables.
- Provide text and JSON reports, strict mode for CI, and separate exit codes for findings and invocation errors.
- Reject empty patterns and flags passed as document patterns instead of silently checking zero documents.
