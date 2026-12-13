---
description: Show the lifecycle state of a migration plan (read-only).
name: plan-status
agent: migration-planner
argument-hint: '(optional) migration slug, e.g. postgres-to-snowflake - omit to list all plans'
---

Report the state of migration plans. This is a read-only lookup.

1. If a slug was given, read `migration-plans/<slug>/handoff.json` and, if
   present, `migration-plans/<slug>/migration-plan.md` section 13. If no slug
   was given, list every folder under `migration-plans/` that contains a
   `handoff.json`.
2. For each plan report: slug, source and target, migration type, recorded
   `phase`, `plan_revision`, `approved` and `approved_at`, assumption counts
   (total / high-impact / unconfirmed high-impact), review result, and any
   `open_questions`.
3. State the next step: which agent and phase continues the work (for example
   "Phase 4 - ask for approval" or "approved - switch to migration-executor").
4. If the plan's section 13 and `handoff.json` disagree, say so plainly.

Do not modify any file, advance any phase or record any approval.
