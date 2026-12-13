# Execution Checklist Policy

Applies to `migration-executor` in Phases 5 and 6. This is the single source
of truth for how the checklist (`<slug>-migration/.sdd/execution-checklist.json`)
is built, ordered and reported against. Shape and fields:
[../../../docs/artifacts_layout.md](../../../docs/artifacts_layout.md).

## Why a checklist exists

Building a codebase is many small steps. A single "done/failed" at the end
hides which step failed and makes interrupted work impossible to resume. The
checklist gives every unit of work an id, a status and a result, updated in
place so progress survives across turns and sessions.

## Task ordering

Tasks are generated from the approved plan, never invented. The order is:

| Order | Task | `phase_ref` | Notes |
|---|---|---|---|
| 1 | Scaffold project structure, configuration layer, logging | `null` | Always first; everything depends on it |
| 2 | `.gitignore` and `.env.example` skeleton | `null` | Completed with real entries in the final step |
| 3..n | One task per plan phase `PH-xx`, in plan order: the phase module and its tests | `PH-xx` | Same order as plan section 6; a phase never gets two modules, a module never serves two phases |
| n+1 | Phase runner / orchestration entry point | `null` | Depends on every phase task |
| n+2 | Rollback procedure document (and script, if the plan specifies one) | the cutover phase, if any | Depends on the cutover task |
| n+3 | `.env.example` and config layer finalised against code | `null` | Every variable referenced in code appears, and vice versa |
| n+4 | Project `README.md` | `null` | Uses the README template |
| n+5 | `.sdd/traceability.md` | `null` | Built from the plan's traceability matrix |
| n+6 | Consistency check | `null` | See below; depends on everything above |
| n+7 | `.sdd/build-report.md` and review presentation | `null` | Depends on the consistency check |

### Skipped tasks

A task for an optional capability the plan did not include (for example an
incremental-sync module when the strategy has none) is **not generated**.
Do not create `skipped` rows for things the plan never had. Use `skipped`
only when a task was generated and later determined to need no work (for
example a refinement removed the need).

### Blocked tasks

Create a task as `blocked` only when it depends on information the user must
supply and no placeholder can stand in for it. Because the executor uses
placeholders for runtime values, this should be rare.

## Task shape and statuses

Valid `status` values: `pending`, `in_progress`, `done`, `blocked`,
`failed`, `skipped`.

| Transition | Rule |
|---|---|
| `pending` -> `in_progress` | Set when work on the task starts |
| `in_progress` -> `done` | Set with a short `result` (path written) |
| `in_progress` -> `failed` | Set with the error text as `result`; the task is retried or reported, never silently dropped |
| `pending` -> `skipped` | Only with a one-line reason in `result` |
| any -> `blocked` | Set with the missing input named in `result` |

`optional: true` tasks never gate delivery. The checklist is complete when
every non-optional task is `done` or `skipped`.

## Consistency check (task n+6)

Before the single review checkpoint (gate G6) the executor verifies, and
fixes any mismatch before presenting:

1. Every plan phase `PH-xx` has a module in the project, and the README
   usage section lists them in plan order with no gaps.
2. Every environment variable and configuration key referenced in code
   appears in `.env.example` or the config layer, and every entry in those
   files is referenced by code (no orphans).
3. Every `CFG-xx` placeholder in the plan appears in `.env.example` or the
   config layer.
4. Every `VAL-xx` check in the plan is implemented or documented as a
   runnable step, and the README explains how to run it.
5. The rollback procedure in `docs/` matches the plan's rollback section.
6. The tests run and pass (or the exact reason they cannot, such as a missing
   runtime, is recorded in the build report).
7. The secret scan finds no real credential anywhere in the project.

A mismatch is **never presented**: fix first, then present.

## Executor reporting discipline

- Before starting a task, mark it `in_progress` and say so.
- After it concludes, mark it `done`/`failed`/`blocked` with a short result
  and report that one task's outcome. Do not batch several tasks into one
  silent update.
- The checklist file is the durable source of truth. Re-reading it must
  always reflect the latest state, across turns and sessions. Resume from
  the first task that is not `done` or `skipped`; never restart from scratch
  and never silently redo a `done` task.
- In the refinement loop, new or changed work is added as new tasks
  (`T-xx`) with `phase_ref` set where applicable, and the checklist `phase`
  becomes `refining`.
