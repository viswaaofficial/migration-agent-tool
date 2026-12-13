# Artifacts Layout

> **Binding convention.** Every agent that writes a migration artifact MUST
> use the paths, names and schemas defined here - never invent a different
> folder shape. This document is the single source of truth for what is
> written, where, by whom, and in which shape.

## Two roots, two owners

A migration produces artifacts in two clearly separated locations in the
user's workspace (never inside `.github/`):

| Root | Owner | Purpose | May the other agent edit it? |
|---|---|---|---|
| `migration-plans/<slug>/` | `migration-planner` | The specification: approved plan and hand-off state | No - the executor treats it as read-only |
| `<slug>-migration/` | `migration-executor` | The implementation: the generated, runnable codebase and its delivery records | No - the planner never touches it |

This separation is what makes the lifecycle auditable: the plan is the
contract, the project is the deliverable, and neither agent can silently
rewrite the other's work.

## Layout

```
migration-plans/
  <slug>/
    migration-plan.md              <- human-reviewed specification (sections 0-14)
    handoff.json                   <- machine-readable state + approval flag

<slug>-migration/
  README.md                        <- production-grade project documentation
  .env.example                     <- every secret / runtime value as a placeholder
  .gitignore                       <- excludes the real .env, local output, logs
  config/                          <- non-secret configuration with commented placeholders
  <source tree per stack>          <- one module per plan phase (PH-xx), config layer, runner
  tests/                           <- tests for mapping, validation and runner logic
  docs/                            <- rollback procedure, operational notes
  .sdd/
    execution-checklist.json       <- task-by-task build/delivery tracker
    traceability.md                <- requirement -> phase -> module -> validation
    build-report.md                <- consistency-check result and delivery summary
```

## Naming rules

- **`<slug>`**: short, lowercase, kebab-case, derived from the migration's
  source and target (`postgres-to-snowflake`, `scala-to-pyspark`,
  `onprem-vm-to-container-platform`). Pattern: `^[a-z0-9]+(-[a-z0-9]+)*$`.
  The planner states the slug it chose; it asks only if genuinely
  ambiguous.
- **Project folder**: `<slug>-migration/` unless the user has already named
  a different folder in the session.
- **Identifiers inside a plan** (stable, never renumbered once approved
  unless the plan revision changes):

  | Prefix | Meaning | Example |
  |---|---|---|
  | `REQ-` | Requirement | `REQ-07` |
  | `PH-` | Implementation phase (maps 1:1 to a module) | `PH-03` |
  | `VAL-` | Validation check | `VAL-02` |
  | `RSK-` | Risk | `RSK-04` |
  | `ASM-` | Assumption | `ASM-05` |
  | `Q-` | Open question | `Q-01` |
  | `CFG-` | Configuration placeholder | `CFG-09` |
  | `T-` | Execution checklist task | `T-12` |

## Ownership and write scope

| Artifact | Written by | Phase | Notes |
|---|---|---|---|
| `migration-plans/<slug>/handoff.json` | planner | 1 (created), updated every phase | Source of truth for the resume router |
| `migration-plans/<slug>/migration-plan.md` | planner | 3 (drafted), 4 (finalised) | Mutated only by the planner |
| `<slug>-migration/**` (code, config, docs) | executor | 6 | Executor's only write location besides `.sdd/` |
| `<slug>-migration/.sdd/execution-checklist.json` | executor | 5 (created), 6 (updated per task) | Source of truth for the executor's resume router |
| `<slug>-migration/.sdd/traceability.md` | executor | 6 | Built from the plan's traceability matrix |
| `<slug>-migration/.sdd/build-report.md` | executor | 6 | Consistency-check outcome, defaults chosen, placeholders outstanding |

Nothing is written anywhere else. Neither agent writes inside `.github/`
during a migration run.

## `handoff.json` schema

Template: [../templates/handoff.template.json](../templates/handoff.template.json).

| Field | Type | Description |
|---|---|---|
| `schema_version` | string | Currently `"1.0"` |
| `slug` | string | The migration slug |
| `created_at` | ISO 8601 string | Creation time of the plan |
| `updated_at` | ISO 8601 string | Time of the last change to the plan or this file |
| `migration_type` | string | Catalog id from [../knowledge/context/migration_type_catalog.md](../knowledge/context/migration_type_catalog.md) (`other` if none fits) |
| `source` | object | `{ "name": "...", "type": "..." }` - generic names only, never credentials or hostnames |
| `target` | object | `{ "name": "...", "type": "..." }` |
| `strategy` | string | The recommended strategy's name |
| `phase` | string | `intake`, `discovery`, `design`, `self_critiqued`, `approved` |
| `plan_revision` | integer | Starts at `1`; incremented on every content change after the first draft is presented |
| `approved` | boolean | `true` only after explicit user approval of the current `plan_revision` |
| `approved_at` | ISO 8601 string or `null` | Time of approval |
| `approver_note` | string or `null` | Free-text note supplied with the approval |
| `assumptions` | object | `{ "total": n, "high_impact": n, "unconfirmed_high_impact": n }` |
| `review` | object | `{ "passed": bool, "blocking_issues": n, "warnings": n }` from Phase 4 |
| `open_questions` | array of strings | Unresolved Tier-A questions or items for the user, empty when none |

### Keeping the two plan artifacts in sync

`handoff.json` and the plan's **Approval** section (section 13) describe the
same facts. They must never disagree:

| Plan section 13 | `handoff.json` |
|---|---|
| `Status: Pending Approval` | `approved: false`, `approved_at: null` |
| `Status: Approved` | `approved: true`, `approved_at` set |
| `Approved revision: N` | `plan_revision: N` |

**Staleness rule.** Any content change to the plan after approval sets
`approved` back to `false`, increments `plan_revision`, updates the plan's
Document Control table and Change Log, and re-presents the plan. The
executor refuses to build when `approved` is not `true` or when the plan's
`Approved revision` differs from `plan_revision`.

## `execution-checklist.json` schema

Template: [../templates/execution-checklist.template.json](../templates/execution-checklist.template.json).
Task ordering and status rules are defined in
[../knowledge/requirements/common/checklist_policy.md](../knowledge/requirements/common/checklist_policy.md).

| Field | Type | Description |
|---|---|---|
| `schema_version` | string | Currently `"1.0"` |
| `slug` | string | The migration slug |
| `project_folder` | string | The generated project folder name |
| `plan_revision` | integer | The plan revision this checklist was built against |
| `phase` | string | `checklist_generated`, `executing`, `delivered`, `refining` |
| `created_at`, `updated_at` | ISO 8601 string | Timestamps |
| `tasks` | array | Task objects, below |

Task object:

| Field | Type | Description |
|---|---|---|
| `id` | string | `T-01`, `T-02`, ... |
| `phase_ref` | string or `null` | The plan phase (`PH-xx`) the task implements, `null` for cross-cutting tasks |
| `description` | string | What the task produces |
| `target_path` | string | Repo-relative path of the file/module it creates or changes |
| `status` | string | `pending`, `in_progress`, `done`, `blocked`, `failed`, `skipped` |
| `optional` | boolean | Optional tasks never block delivery |
| `depends_on` | array of strings | Task ids that must be `done`/`skipped` first |
| `result` | string or `null` | Short outcome (path written, error text) |
| `updated_at` | ISO 8601 string or `null` | Last status change |

## Adding a new artifact kind

1. Decide whether it is machine state (JSON) or a human-reviewed document
   (Markdown).
2. Decide the owner: the planner owns anything under `migration-plans/`, the
   executor owns anything under `<slug>-migration/`.
3. Document it in this file (layout tree, ownership table, schema) before
   any agent or playbook writes it.
