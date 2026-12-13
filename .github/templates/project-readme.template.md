# <Migration title: Source to Target>

<!--
  Template used by migration-executor (Phase 6) for the generated project's README.md.
  Every section must reflect the ACTUAL generated project and the ACTUAL approved plan.
  Delete these guidance comments. Do not pad with generic filler. Never include real secret values.
-->

<One paragraph: what this codebase does, which migration (source -> target) it implements,
which approved plan revision it was built from (`migration-plans/<slug>/`, revision N).>

## Prerequisites

- Runtime and tooling: <language/runtime version, package manager, CLI tools>
- Access required: <read access to source, write access to target - described generically>
- Accounts or resources that must exist beforehand: <...>

## Setup

1. <Obtain the folder (clone or copy).>
2. <Create and activate an isolated environment.>
3. <Install dependencies.>
4. <Run the test suite to confirm the toolchain works.>

## Environment configuration

1. Copy `.env.example` to `.env`.
2. Fill in each value locally. Never commit `.env`.

| Variable / config entry | Purpose | Secret? | Plan reference |
|---|---|---|---|
| `<NAME>` | <purpose, without repeating any value> | Yes / No | CFG-xx |

## Project structure

<Tree or table that matches the generated layout exactly.>

| Path | Responsibility | Plan phase |
|---|---|---|
| `<path>` | <...> | PH-xx |

## Usage

All phases support a dry-run mode that performs read-only checks and writes nothing to the target.
Run each phase in plan order:

1. **PH-01 <name>:** `<exact command>`
2. **PH-02 <name>:** `<exact command>`

<A full-run command, if the runner provides one.>

## Validation & verification

<How to run each validation check (VAL-xx), what the output means, and the pass criterion for each.>

## Rollback procedure

<Concrete ordered steps matching the plan's rollback section, including the objective triggers (VAL-xx).>

## Assumptions made during generation

- <Stack/default choices the executor made because the plan did not pin them down.>
- <Placeholders the user must fill in before a real run.>

## Troubleshooting / FAQ

| Symptom | Likely cause | Resolution |
|---|---|---|
| <Connection refused / timeout> | <...> | <...> |
| <Permission denied> | <...> | <...> |
| <Missing environment variable> | <...> | <...> |

## Support / ownership

| Role | Name / team | Contact |
|---|---|---|
| Migration owner | <to be filled in> | <...> |
| Source system owner | <to be filled in> | <...> |
| Target platform owner | <to be filled in> | <...> |
