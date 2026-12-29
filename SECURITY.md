# Security policy

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/xsa-dev/llms-lint/security/advisories/new) to contact the maintainers. Do not post sensitive details in public issues or pull requests.

Include the affected version or commit, operating system, command line, expected behavior, observed impact, and a minimal example if possible. Remove credentials, private paths, and proprietary source code from examples and logs.

## Running llms-lint safely

The default scan reads local files. It does not execute examples found in documentation. Treat the output as potentially sensitive because it can contain file paths and text from the repository.

- Only pass trusted executables to `--bin`. The program runs with your permissions and receives `--help` as its only argument. The five-second timeout is not a sandbox.
- In CI, do not let an untrusted checkout choose an executable or control the executable search path. Prefer the default static scan for pull requests from forks.
- Directory traversal uses the standard filesystem service and does not descend into directory symlinks. No package is granted native calls. This is not a sandbox: run scans with read-only access to untrusted checkouts.
