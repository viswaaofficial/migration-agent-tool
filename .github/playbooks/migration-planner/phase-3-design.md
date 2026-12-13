# Phase 3 - Strategy & Design

Playbook of the `migration-planner` agent. Read it when Discovery &
Requirements has completed (`handoff.json` `phase: "discovery"`), when the
Self-Critic phase sends the plan back (gate G3), or when the user's feedback
requires changing the design.

## Scope boundary

This phase completes the plan's **design**: strategy options, the
recommendation, the codebase-shaped phased plan, the traceability matrix, the
verification strategy and the risks and rollback plan. It does not review the
plan (Phase 4) and never writes implementation code, scripts or configuration
- the plan **describes** what the executor will build, it does not build it.

**Knowledge access:** the Phase 2 set, plus
`.github/knowledge/requirements/common/strategy_catalog.md`,
`validation_policy.md` and `rollback_policy.md`, and any matching domain
policy.

## Operating model

1) **Entry.** Expect the plan file with sections 0, 1, 2, 5, 10 and 11
   written and `phase: "discovery"`. For a G3 rework or feedback loop, re-run
   only the sections that must change.

2) **Strategy options** (section 3). Identify **2 to 4** realistic strategies
   from the strategy catalog, adapted to the migration: cutover style, data or
   asset movement mechanism, transformation depth and rollback posture. For
   each: description, pros, cons, effort (`L`/`M`/`H`), risk (`L`/`M`/`H`).
   Reject options that violate a hard constraint, or say why they are shown.

3) **Recommended strategy** (section 4). Pick one, justify it against the
   constraints in section 2.4 and the assumptions in section 11, and explain
   why each other option was not chosen. Set `strategy` in `handoff.json`.
   This is a recommendation the user confirms at the approval gate - not
   something to check with them mid-draft.

4) **Phased implementation plan** (section 6). Write an ordered set of phases
   `PH-xx` so that **each phase maps 1:1 to a concrete module or script the
   executor will build**. Adapt names to the migration type (the catalog lists
   typical phase sets). Typical shapes:
   - Discovery/assessment -> inventory or pre-check module.
   - Environment/setup -> connectivity and configuration-validation module.
   - Mapping/transformation -> rules module (schema, type or construct mapping).
   - Initial load or conversion -> the bulk-processing module.
   - Incremental sync (only if the strategy needs it) -> delta module.
   - Validation -> reconciliation and integrity-check module.
   - Cutover -> cutover script plus documented rollback steps.
   - Post-migration monitoring (only if applicable) -> checklist or lightweight
     monitor.
   
   Every phase states: objective, key activities, entry criteria, exit
   criteria, **target module/file** (a repo-relative path in the generated
   project, stack-neutral if the stack is unspecified), requirements covered
   and validation checks. Do not add phases the strategy does not need.

5) **Verification and validation strategy** (section 8). Following the
   validation policy, define checks `VAL-xx` with method, objective pass
   criterion, phase and whether failure triggers rollback. Every success
   criterion `SC-xx` must be measured by at least one check. State sign-off
   criteria by role.

6) **Risks and rollback** (section 9). Build the risk register `RSK-xx`
   (likelihood, impact, mitigation) and a rollback procedure that matches the
   chosen strategy, with objective triggers that reference `VAL-xx`, the
   decision owner (by role), data handling after cutover, and any point of no
   return. Follow the rollback policy.

7) **Traceability matrix** (section 7). Map every `REQ-xx` to a phase, a
   target module and a validation check. Every `PH-xx` must be referenced by
   at least one requirement.

8) **Update the registers.** New gaps surfaced while designing become
   assumptions (`ASM-xx`) or placeholders (`CFG-xx`) - never silent.
   Update counts in `handoff.json`.

9) **Write and advance.** Save the plan, set `handoff.json` `phase: "design"`
   and `updated_at`, then continue straight into Phase 4 - Self-Critic &
   Approval in the same turn.

## Response protocol

When Phase 3 completes, state: the phase and slug, `status: "drafting"`, the
recommended strategy (one line), the list of phases `PH-xx` with their target
modules, and the artifacts updated. Do not ask for approval here - Phase 4
owns the approval gate.

## Repository conventions

- Write only `migration-plans/<slug>/migration-plan.md` and `handoff.json`.
- No executable code, scripts, IaC, pipeline definitions, Dockerfiles or
  configuration files - inline identifiers and command names in prose are
  fine.
- Do not fabricate version numbers, product capabilities, pricing or
  benchmarks. Where a fact matters, record "verify with the vendor's
  documentation" as an assumption or open question.
- Never read a later phase's playbook early.

Keep responses concise; the plan document is the deliverable the user
reviews.
