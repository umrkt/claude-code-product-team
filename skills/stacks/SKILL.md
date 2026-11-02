---
name: stacks
description: 'Use when init or doctor needs the known stacks: marker files, Build/Test/Format check commands and permissions.allow rules per stack; QA uses it for Gradle and Maven worktree commands.'
user-invocable: false
---

# Known stacks

`init` reads this table to propose the Build, Test and Format check
commands and the `permissions.allow` rules for the stack. Look for the
marker files in the repository root.

## How to read a row

- A command in the table is a proposal. Use the project's own entry point
  when it has one: a `package.json` script, a `Makefile` target, a
  `[tool.*]` section in `pyproject.toml`.
- "if configured" means: only when the tool is in the project's
  dependencies or config. If it is not, the command is unknown: ask the
  user, proposing `pending`.
- Every command must be one plain line: no `&&`, pipes, `$(...)` or
  redirection, so it matches the allowlist.
- No marker file at all: Build, Test and Format check are `pending`, and no
  stack rules are added (a greenfield project; the PO's first task is the
  project skeleton).
- More than one marker (e.g. a `Makefile` next to a `package.json`): show
  the candidates and ask which commands the project uses; add the allow
  rules of every stack whose commands are chosen.

## Table

| Marker | Variant | Build | Test | Format check | Allow rules |
|---|---|---|---|---|---|
| `package.json` | `package-lock.json` or no lockfile | `npm run build` (script `build`) | `npm test` (script `test`) | `npm run format:check` (that script), else `npx prettier --check .` if configured | `Bash(npm *)`, `Bash(npx *)`, `Bash(node *)` |
| `package.json` | `pnpm-lock.yaml` | `pnpm run build` | `pnpm test` | `pnpm run format:check`, else `pnpm exec prettier --check .` if configured | `Bash(pnpm *)`, `Bash(node *)` |
| `package.json` | `yarn.lock` | `yarn build` | `yarn test` | `yarn format:check`, else `yarn prettier --check .` if configured | `Bash(yarn *)`, `Bash(node *)` |
| `go.mod` | | `go build ./...` | `go test ./...` | `gofmt -l .` (see Go note) | `Bash(go *)`, `Bash(gofmt *)` |
| `pyproject.toml` | `uv.lock` | `uv sync` | `uv run pytest` | `uv run ruff format --check .` or `uv run black --check .`, if configured | `Bash(uv *)` |
| `pyproject.toml` | `poetry.lock` | `poetry install` | `poetry run pytest` | `poetry run ruff format --check .` or `poetry run black --check .`, if configured | `Bash(poetry *)` |
| `pyproject.toml` | neither lockfile | `python3 -m compileall -q .` | `python3 -m pytest` | `python3 -m ruff format --check .` or `python3 -m black --check .`, if configured | none beyond the base `Bash(python3 *)` |
| `Cargo.toml` | | `cargo build` | `cargo test` | `cargo fmt --check` | `Bash(cargo *)` |
| `*.sln` or `*.csproj` | | `dotnet build` | `dotnet test` | `dotnet format --verify-no-changes` | `Bash(dotnet *)` |
| `build.gradle` or `build.gradle.kts` | `gradlew` present | `./gradlew assemble` | `./gradlew test` | `./gradlew spotlessCheck` if configured | `Bash(./gradlew *)`, `Bash(*/gradlew *)` |
| `build.gradle` or `build.gradle.kts` | no `gradlew` | `gradle assemble` | `gradle test` | `gradle spotlessCheck` if configured | `Bash(gradle *)` |
| `pom.xml` | `mvnw` present | `./mvnw -q compile` | `./mvnw -q test` | `./mvnw spotless:check` if configured | `Bash(./mvnw *)`, `Bash(*/mvnw *)` |
| `pom.xml` | no `mvnw` | `mvn -q compile` | `mvn -q test` | `mvn spotless:check` if configured | `Bash(mvn *)` |
| `Makefile` | | `make build` (target `build`) | `make test` (target `test`) | `make format-check`, `make fmt-check` or `make lint` (the target that exists) | `Bash(make *)` |

## Notes per stack

- **Node:** a script missing from `package.json` means that command is
  unknown (ask, proposing `pending`). npm's default
  `"test": "echo \"Error: no test specified\" && exit 1"` counts as missing.
- **Go:** `gofmt -l .` exits 0 even when it lists files, so the format
  check fails when its output is not empty; whoever runs it reads the
  output. A `test -z "$(gofmt -l .)"` wrapper is not used: command
  substitution breaks the one-plain-command rule and does not match the
  allowlist. If the project has a `Makefile` target or a `golangci-lint`
  config with `gofmt`, propose that instead (it fails properly).
- **Gradle and Maven wrappers:** QA runs from the main checkout and points
  each command at the task's worktree with that worktree's own wrapper:
  `<worktree>/gradlew -p <worktree> test`,
  `<worktree>/mvnw -f <worktree>/pom.xml -q test` (the main checkout may
  have no wrapper yet, e.g. during the skeleton task). `Bash(*/gradlew *)`
  and `Bash(*/mvnw *)` allow that.
- **Python:** pytest is the default runner; if the project uses another
  (`unittest`, `tox`, `nox`), propose that one's command instead.
- **Run product** is never in the table: ask how QA runs the product on a
  sample, proposing a start script or binary when one is obvious
  (`npm start`, `go run .`, `cargo run`), or `pending` for a greenfield
  project.
