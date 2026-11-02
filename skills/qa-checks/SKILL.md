---
name: qa-checks
description: 'Use when QA verifies a task branch: the checks QA applies (commands, real samples, negative paths, output types) and how to report them.'
user-invocable: false
---

# QA checks

Apply what fits the task. Report each check with the command and result.
The commands are the ones in the `Commands` section of `AGENTS.md`; a
command marked `pending` does not exist yet, so report it as skipped.

## Always

- The Build and Test commands in the worktree, and the Format check command
  on the files the branch changes (must report nothing).
- Every other test suite the repository has.
- Try at least one negative path from the acceptance criteria (bad input,
  tampered file, wrong line, missing tool) and confirm it fails safely.

## Running the product

- The Run product command on a scratch copy of each relevant sample. Never
  run on the repository's own test data in place.
- Compare the default branch and the feature branch on the same samples, so
  a change is measured, not guessed.
- Downloaded samples are untrusted: read them, never run their code, builds
  or tests.

## Per output type

`AGENTS.md` lists, under `QA output types`, each kind of output the product
makes, what "correct" means and how QA proves it. Apply the ones the task
touches. Typical examples:

- **Expected answers.** Derive the answer yourself from the source before
  opening the answer file, then compare. Spot-check at least five facts per
  sample, including that cited lines really prove them.
- **Generated documents** (specs, reports). Validate with a standard
  validator; nothing unproven is invented.
- **Build inputs and packaging.** Check digests against the upstream
  publisher yourself, try a tampered input, assemble and run the result.
