# Proposal

## Why

Outdated paths, commands and function names force developers and agents to check documentation manually. Repeated content takes up context space, but ordinary link checks do not flag it.

## What Changes

- Add a standalone native llms-lint binary for local use and CI.
- Check paths, local command interfaces and symbol references against repository files. Request help only from explicitly specified programs.
- Show estimated token counts, duplicated content and long introductions without examples.
- Output text or JSON with finding locations and distinguish lint failures from startup errors.

## Capabilities

### New Capabilities

- `llms-lint`: check documentation against the local repository and estimate context costs in a single run.

### Modified Capabilities

## Impact

This new Blood project needs a package, test repositories, instructions for agents and a README. It does not need network access, external tokenizers or automatic fixes.
