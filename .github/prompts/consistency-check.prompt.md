---
description: Re-run the plan-to-code consistency check on a generated migration project.
name: consistency-check
agent: migration-executor
argument-hint: 'migration slug, e.g. postgres-to-snowflake'
---

Verify that the generated project still matches its approved plan.

1. Read `migration-plans/<slug>/migration-plan.md` (read-only) and
   `<slug>-migration/.sdd/execution-checklist.json`. If the project does not
   exist, say so and stop.
2. Run every check in
   `.github/knowledge/requirements/common/checklist_policy.md`: every plan phase
   has a module and the README lists them in plan order; environment variables
   and config keys in code match `.env.example` and the config layer in both
   directions; every `CFG-xx` and `VAL-xx` is present; the rollback document
   matches the plan; tests pass (or the reason they cannot run); no real
   credential anywhere in the project.
3. Compare `plan_revision` in the checklist with the plan's `handoff.json`, and
   report if the plan changed since the last build.
4. Report each check with Pass/Fail and the exact files involved. If the user
   asks for fixes, apply them as incremental edits and add checklist tasks.

Do not read `.env`, change the plan, or run anything against a real system.
