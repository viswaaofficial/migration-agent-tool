---
description: Start a new migration plan from a description or an attached requirement document.
name: new-migration
agent: migration-planner
argument-hint: '<describe the migration, e.g. "on-premises relational database to a cloud data warehouse"> or attach a requirement document'
---

Start a new migration plan using the first four phases of the lifecycle.

1. Treat the argument, and any attached or referenced requirement document, as
   your complete input. Read an attached document in full.
2. Run Phase 1 (Intake): identify the source, target and migration type, screen
   for pasted secrets, choose the slug and create
   `migration-plans/<slug>/handoff.json`.
3. Continue through Phase 2 (Discovery & Requirements), Phase 3 (Strategy &
   Design) and Phase 4 (Self-Critic & Approval) in a single drafting pass.
   Ask only the questions permitted by the assumption policy: the minimal
   identification question, and at most one batched round of blocking facts.
4. Present the full self-critic review, the high-impact assumptions and the
   plan summary, then ask for explicit approval and stop.

Do not write implementation code, run commands or touch version control. If the
argument is empty, ask for the source and target systems and nothing else.
