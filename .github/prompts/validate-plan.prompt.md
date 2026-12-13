---
description: Review an existing migration plan against the plan quality policy (report only).
name: validate-plan
agent: migration-planner
argument-hint: 'migration slug, e.g. postgres-to-snowflake'
---

Review the named plan against the plan quality policy and report the result.
This is a read-only review; it does not change the plan or its approval.

1. Read `migration-plans/<slug>/migration-plan.md` and `handoff.json`. If either
   is missing, say so and stop.
2. Read `.github/knowledge/requirements/common/plan_quality_policy.md` and any
   matching domain policy.
3. Evaluate every check (Q1-Q13 and any domain checks). Print the full review
   block: each check with Pass/Fail and failure impact, then all blocking
   issues and all warnings.
4. Report whether the plan is ready to approve, and which phase should fix each
   blocking issue.

Do not edit any file, change `approved`, or increment `plan_revision`. If the
user wants fixes applied, tell them to continue the plan with
**migration-planner**.
