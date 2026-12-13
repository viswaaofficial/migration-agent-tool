# Codebase Standards (Generated Migration Projects)

Applies to `migration-executor` in Phase 6. These standards define what a
generated migration project must look like regardless of technology stack.
Organisations may tighten or relax them here; the executor treats this file
as binding.

## Required logical components

The physical layout follows the stack's conventions. Every generated project
must contain these components:

| Component | Requirement |
|---|---|
| Configuration layer | One module that reads **all** configurable values from environment variables and/or committed config files; no other module reads the environment directly |
| Logging | Structured, levelled logging configured once; never `print` for diagnostics; secrets are never logged |
| Phase modules | One module per plan phase `PH-xx`, named so the phase id is discoverable (for example `phase_03_bulk_load`) |
| Runner | A single entry point that runs phases in plan order, supports running one phase, and supports `--dry-run` |
| Validation | The plan's `VAL-xx` checks implemented as runnable checks, not placeholders |
| Cutover and rollback | Cutover module/script if the plan has a cutover phase; a rollback document in `docs/`; a rollback script only if the plan specifies one |
| Tests | Automated tests for mapping/transformation logic, validation logic and runner behaviour |
| Documentation | `README.md` per [../../../templates/project-readme.template.md](../../../templates/project-readme.template.md) |
| Delivery records | `.sdd/` folder: checklist, traceability, build report |
| Secrets hygiene | `.env.example` and `.gitignore` per the rules below |

## Safety defaults

- **Dry-run first.** Every phase that would change a system supports a
  `--dry-run` mode that performs read-only checks and reports what it would
  do. Dry-run is the documented first step in the README.
- **Real runs are explicit.** A run that mutates a source or target system
  requires an explicit flag (for example `--execute`) so a mistyped command
  cannot change data.
- **Idempotent and re-runnable.** Re-running a phase with the same inputs
  must not duplicate data, re-apply completed work or corrupt state. Use
  natural keys, upserts, completion markers or a run ledger as the stack
  allows.
- **Fail loudly.** Non-zero exit status on any failed check or phase; never
  swallow an exception and continue.
- **No destructive defaults.** Nothing deletes, truncates or overwrites
  source data. Destructive target operations (replace, truncate) are
  opt-in and named in the README.
- **Bounded work.** Bulk operations are batched using a configurable batch
  size, never "everything at once".

## Configuration and secrets

- Never hardcode a real value anywhere in source: hostnames, ports, schema
  or table names, batch sizes, thresholds, identifiers.
- `.env.example` lists every secret and runtime value as a placeholder with
  an inline comment saying what it is and where it is typically obtained.
  Template: [../../../templates/env.example.template](../../../templates/env.example.template).
- Non-secret but unresolved values are exposed as commented entries in the
  committed config layer with example-only placeholder values.
- `.gitignore` excludes the real `.env`, local output, run ledgers, logs and
  virtual environments.
- If the user pastes a real secret into chat, never write it to any file.
  Remind them to place it only in their own local `.env`.

## Code quality

- Pin or constrain dependency versions in the stack's manifest; do not
  invent version numbers - use what the package manager resolves, or state
  that versions must be confirmed by the user.
- Small, single-purpose functions; no dead code; no commented-out code.
- Comments only for non-obvious intent, one line where possible.
- Input validation at system boundaries (config, CLI, external data).
  Identifiers that reach a query or command are validated or parameterised,
  never concatenated from untrusted input.
- No real data samples, customer data or production identifiers in tests or
  fixtures. Use synthetic data.

## Technology stack selection

Order of precedence:

1. The stack named in the approved plan (section 5.6).
2. The stack implied by the target system's native tooling, when the plan
   names a target but no stack.
3. A widely available, readable default for the migration type (for example
   Python for data and scripted infrastructure work).

Record the choice and the reason in the README "Assumptions" section and the
build report. Do not ask the user first.

## Tests

- Cover each mapping/transformation rule, each validation check's logic and
  the runner's phase ordering and dry-run behaviour.
- Tests run offline: external systems are replaced by fakes or fixtures.
- The README states the exact command to run them. The consistency check
  runs them when the runtime is available.

## What the executor must not generate

- Real credentials, tokens or connection strings.
- Hardcoded environment values.
- Phases, modules or checks that the approved plan does not contain.
- A different strategy from the approved plan.
