# Validation Policy

Applies to Phase 3 of `migration-planner` (designing the verification
strategy) and to Phase 6 of `migration-executor` (implementing it). A
migration is not done when the data or code has moved; it is done when the
move has been **proven correct**.

## Rules

1. **Every check is objective.** Each `VAL-xx` has a method and a pass
   criterion a machine or a reviewer can evaluate without opinion. "Looks
   right" is not a criterion.
2. **Every success criterion is measured.** Each `SC-xx` in the plan maps to
   at least one `VAL-xx`.
3. **Every requirement is verified.** Each `REQ-xx` maps to at least one
   `VAL-xx` in the traceability matrix.
4. **Tolerances are explicit.** When a tolerance applies (numeric drift,
   latency, acceptable lag), it is stated or registered as a `CFG-xx`
   placeholder. It is never silently assumed to be zero or arbitrary.
5. **Evidence is kept.** Validation output is written in a form a reviewer
   can attach to a sign-off (report file, summary table).
6. **Checks that gate rollback are marked.** The plan marks which checks,
   on failure, trigger the rollback procedure.

## Validation categories

Choose the categories that apply to the migration type; justify any omitted
category.

| Category | Question answered | Example methods (generic) |
|---|---|---|
| **Completeness** | Did everything in scope arrive? | Inventory comparison, count reconciliation, manifest checks |
| **Integrity** | Is what arrived uncorrupted and consistent? | Checksums or hashes, constraint and referential checks, schema comparison |
| **Functional parity** | Does the new system behave like the old one? | Side-by-side output comparison, test-suite parity, golden-file comparison |
| **Performance** | Does it meet performance needs? | Timed runs against a stated target, load comparison |
| **Security and access** | Are access, encryption and permissions correct? | Permission diff, secret-scan, configuration audit |
| **Operational readiness** | Can it be run, monitored and recovered? | Runbook walk-through, monitoring signal check, rollback rehearsal |

## Reconciliation approach

For migrations that move data or assets, define in the plan:

- **Granularity:** totals, per-partition/segment, or per-record.
- **Comparison keys:** what identifies "the same" item on both sides.
- **Sampling:** full comparison, or a defined sampling method and size, with
  the reason full comparison is not used.
- **Mismatch handling:** how mismatches are reported, classified (expected
  difference vs. defect) and resolved.
- **Re-runnability:** the reconciliation can be repeated after fixes.

## Validation stages

| Stage | When | Purpose |
|---|---|---|
| Pre-migration baseline | Before any movement | Capture source counts, checksums, behaviour baselines to compare against later |
| Per-phase checks | After each phase | Fail early; exit criteria of each phase reference these |
| Post-migration reconciliation | After the load or conversion | Full completeness and integrity comparison |
| Pre-cutover gate | Immediately before the switch | Confirm readiness criteria; go/no-go |
| Post-cutover monitoring | After the switch | Confirm production behaviour and watch rollback triggers |

## Sign-off

The plan states who signs off (by role, not name), on what evidence, and what
each outcome means: proceed, proceed with accepted differences, or roll back.

## What the executor implements

- Each `VAL-xx` as a runnable check (not a placeholder), reporting pass/fail
  and returning a non-zero exit status on failure.
- A consolidated validation report.
- README instructions on how to run each check and how to read the output,
  mirroring this policy and the plan's verification strategy.
