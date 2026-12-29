# Security policy

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/xsa-dev/llms-lint/security/advisories/new) to contact the maintainers. Do not post sensitive details in public issues or pull requests.

Include the affected version or commit, operating system, command line, expected behavior, observed impact, and a minimal example if possible. Remove credentials, private paths, and proprietary source code from examples and logs.

## Running llms-lint safely

The scanner only reads local files. It does not run other programs, including commands mentioned in documentation. Treat the output as potentially sensitive because it can contain file paths and text from the repository.

- Since 0.2.0, `--bin` accepts saved help text, not executable paths. Capture help separately from a trusted installation. Never run an untrusted binary to generate a snapshot.
- Use reviewed snapshots in CI. Untrusted or outdated help text can hide invalid flags.
- Directory traversal uses the standard filesystem service and does not descend into directory symlinks. No package is granted native calls. This is not a sandbox: run scans with read-only access to untrusted checkouts.
