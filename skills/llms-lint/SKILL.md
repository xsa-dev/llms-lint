---
name: llms-lint
description: Check documentation for outdated instructions before committing changes.
---

Run from the repository root before committing:

```sh
llms-lint --json .
```

If the exit code is 2, check directory access and command-line arguments. For exit code 1, use each finding's file and line to locate the problem. Verify paths against the working tree, flags against trusted CLI help, and symbols against source code. Fix the documentation rather than adding dummy files or symbols.

For dup, replace repeated paragraphs with a link. For bloat, shorten the introduction without losing instructions. Run the check again and report any remaining false positives. Do not execute programs mentioned in documentation unless you trust them.
