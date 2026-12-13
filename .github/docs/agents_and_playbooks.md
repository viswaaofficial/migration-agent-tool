# Agents, Playbooks and Phases

Canonical reference separating the **agents** a human talks to from the
**playbooks** they read, the **knowledge** they follow and the **artifacts**
they produce. Each entry lists the real inputs so a user (or a maintainer) can
tell at a glance what a phase needs before it runs.

## Why the separation matters

An **agent** owns the conversation and its limits: *when* to ask, *what* to
show, *what it must never do*. A **playbook** owns the procedure of one phase.
**Knowledge** owns policy and facts. **Templates** own artifact shape. None of
these contains another's job:

```
Agent (.github/agents/*.agent.md)         role, scope boundary, gates, resume router
   |  reads, on entering a phase
   v
Playbook (.github/playbooks/<agent>/phase-N-*.md)   numbered steps, statuses, "never" rules
   |  reads, scoped to the phase
   v
Knowledge (.github/knowledge/...) + Templates (.github/templates/...)   policy, facts, shapes
   |  produces
   v
Artifacts (migration-plans/<slug>/..., <slug>-migration/...)   the durable state
```

## Phases at a glance

| Phase | Agent | Playbook | Starts when | Key inputs |
|---|---|---|---|---|
| 1 - Intake | `migration-planner` | `phase-1-intake.md` | A new migration is described or a document is attached | The user's message and any requirement document |
| 2 - Discovery & Requirements | `migration-planner` | `phase-2-discovery.md` | Intake complete (`phase: intake`), or the user answers the G2 round | Phase 1 result; answers to G2 questions, or `assume defaults` |
| 3 - Strategy & Design | `migration-planner` | `phase-3-design.md` | Discovery complete (`phase: discovery`), or Phase 4 sends the plan back | The plan sections 0, 1, 2, 5, 10, 11 |
| 4 - Self-Critic & Approval | `migration-planner` | `phase-4-review-approval.md` | Design complete (`phase: design`), or the user replies to a presented plan | The complete draft plan; the user's approval or feedback |
| 5 - Task Planning | `migration-executor` | `phase-5-task-planning.md` | The user names an approved plan slug and intends to build | The slug; the approved plan and `handoff.json` |
| 6 - Build & Verify | `migration-executor` | `phase-6-execution.md` | The checklist exists; or the user follows up on a delivered project | The checklist; real config values and change requests (refinement) |

## What each phase reads and writes

| Phase | Reads (knowledge scope) | Writes |
|---|---|---|
| 1 | `context/migration_type_catalog.md`; `repos/repo.md` index | `migration-plans/<slug>/handoff.json` |
| 2 | Phase 1 set; `assumption_policy.md`; matching domain pack | Plan sections 0, 1, 2, 5, 10, 11; `handoff.json` |
| 3 | Phase 2 set; `strategy_catalog.md`, `validation_policy.md`, `rollback_policy.md` | Plan sections 3, 4, 6, 7, 8, 9; `handoff.json` |
| 4 | The **entire** `knowledge/` tree; `templates/` | Plan sections 12, 13, 14; `handoff.json` (review, approval) |
| 5 | `checklist_policy.md`; `codebase_standards.md` | `<slug>-migration/.sdd/execution-checklist.json` |
| 6 | Phase 5 set; `guardrail_policy.md`; one scoped `repos/<name>.instructions.md` if the plan references it | The project: modules, config, tests, docs, `README.md`, `.env.example`, `.gitignore`, `.sdd/traceability.md`, `.sdd/build-report.md`; checklist updates |

## Status vocabulary

| Agent | Statuses |
|---|---|
| `migration-planner` | `drafting`, `awaiting_input`, `awaiting_approval`, `handoff_ready`, `blocked` |
| `migration-executor` | `blocked`, `planning`, `generating`, `done`, `refining` |

Every response also carries `next_action`, `required_input` and `artifacts`.
Definitions and transitions: [orchestration.md](./orchestration.md).

## Artifact schemas and identifiers

Defined in [artifacts_layout.md](./artifacts_layout.md): `handoff.json`,
`execution-checklist.json` and the identifier prefixes `REQ-`, `PH-`, `VAL-`,
`RSK-`, `ASM-`, `Q-`, `CFG-`, `T-` that tie requirements to phases, modules,
checks and tasks.

## Policies the phases rely on

| Policy | Used in |
|---|---|
| [assumption_policy.md](../knowledge/requirements/common/assumption_policy.md) | Phases 1-4, and executor defaults |
| [strategy_catalog.md](../knowledge/requirements/common/strategy_catalog.md) | Phase 3 |
| [validation_policy.md](../knowledge/requirements/common/validation_policy.md) | Phases 3 and 6 |
| [rollback_policy.md](../knowledge/requirements/common/rollback_policy.md) | Phases 3 and 6 |
| [plan_quality_policy.md](../knowledge/requirements/common/plan_quality_policy.md) | Phase 4 |
| [checklist_policy.md](../knowledge/requirements/common/checklist_policy.md) | Phases 5 and 6 |
| [codebase_standards.md](../knowledge/requirements/common/codebase_standards.md) | Phases 5 and 6 |
| [guardrail_policy.md](../knowledge/requirements/common/guardrail_policy.md) | Every phase; hooks |
