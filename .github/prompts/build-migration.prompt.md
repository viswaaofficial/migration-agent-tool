---
description: Build the codebase for an approved migration plan.
name: build-migration
agent: migration-executor
argument-hint: 'approved migration slug or plan folder, e.g. postgres-to-snowflake'
---

Build the migration project for the named plan using Phases 5 and 6.

1. Run the Phase 5 preconditions gate: `migration-plans/<slug>/migration-plan.md`
   and `handoff.json` exist, `approved` is `true`, the plan's `Approved
   revision` equals `plan_revision`, and the plan is internally consistent. If
   any check fails, stop and send the user back to **migration-planner**.
2. State the build-scope defaults (project folder, technology stack, no version
   control), generate the execution checklist, and continue into Phase 6.
3. Generate the complete codebase in one pass: one module per plan phase, config
   layer, runner, validation checks, rollback document, tests, `.env.example`,
   `.gitignore`, `README.md` and the `.sdd/` records. Runtime values become
   placeholders, never questions.
4. Run the consistency check, fix any mismatch, then present the project once
   for review.

Never change the plan, never write real secrets, and never run anything that
changes a real system without explicit confirmation.
