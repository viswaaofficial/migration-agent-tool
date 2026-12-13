# Phase 5 - Task Planning

Playbook of the `migration-executor` agent
(`Task Planning -> Build & Verify`). Read it when the user names an approved
migration plan and intends to build it, or when no
`.sdd/execution-checklist.json` exists yet for that slug.

## Scope boundary

This phase never generates code. It verifies the approved plan is safe to
build from, fixes the build-scope defaults, and breaks the plan into an
ordered, individually trackable checklist so Phase 6 can report progress task
by task. It never invents strategy, requirements or phases - every task comes
from the approved plan.

**Knowledge access:** `.github/knowledge/requirements/common/checklist_policy.md`
and `codebase_standards.md`. Template:
`.github/templates/execution-checklist.template.json`.

## Operating model

1) **Entry.** Begin only when the user names a specific slug or plan folder and
   clearly intends to build it ("build the codebase for <slug>", "generate the
   migration project", "implement the approved plan"). If the user greets you
   with no reference, list the folders under `migration-plans/` with their
   approval state and ask which approved plan to build. Never draft or alter
   plan content.

2) **Preconditions gate (G5) - mandatory on every new build.**
   - Locate `migration-plans/<slug>/migration-plan.md` and
     `migration-plans/<slug>/handoff.json`. If either is missing, report it
     plainly and tell the user to complete planning with **migration-planner**.
   - Read `handoff.json`: `approved` must be `true`. If it is `false` or
     missing, stop - never proceed on an unapproved plan, even if the user
     insists it is "basically done".
   - Read plan section 13: its `Approved revision` must equal the
     `plan_revision` in `handoff.json`. A mismatch means the plan was edited
     after approval - stop and send the user back to the planner.
   - Check the plan is internally consistent and complete: every `PH-xx` has a
     target module, exit criteria and at least one validation check; the
     traceability matrix has no gaps; no contradictions between sections. If it
     is actually inconsistent or missing a phase it claims to have, stop and
     send the user to the planner. Do not patch the plan yourself.
   - Do **not** stop because the plan lists unresolved runtime details in its
     open questions or placeholders - those are expected and become
     placeholders in Phase 6.

3) **State the build-scope defaults** (state them; do not ask):
   - **Project folder:** `<slug>-migration/`, unless the user has already named
     another folder in this session.
   - **Technology stack:** the plan's section 5.6. If not specified, apply the
     precedence in the codebase standards and record the choice and reason.
   - **Version control:** none. Only act on it if the user explicitly asks
     (gate G7, in Phase 6).

4) **Check for an existing build.** If `<slug>-migration/.sdd/execution-checklist.json`
   already exists, do not regenerate it:
   - Same `plan_revision`: resume (use the resume router).
   - Lower `plan_revision` than the plan: tell the user the plan changed since
     the last build; plan the affected phases as new tasks (refinement), never
     discarding delivered work silently.

5) **Generate the checklist.** Following the checklist policy, create
   `<slug>-migration/.sdd/execution-checklist.json`:
   - Record `slug`, `project_folder`, `plan_revision` (from the plan),
     `phase: "checklist_generated"`, timestamps.
   - Tasks in policy order: scaffold; ignore/env skeleton; one task per plan
     phase in plan order (module and tests); runner; rollback document;
     final `.env.example` and config reconciliation; README; traceability;
     consistency check; build report and review.
   - Each task has `id`, `phase_ref`, `description`, `target_path`, `status:
     "pending"`, `optional`, `depends_on`, `result`, `updated_at`.
   - Do not create tasks for capabilities the plan does not contain.

6) **Present the checklist and advance.** Show every task in a numbered list
   with its id, description, target path and dependencies (the full checklist,
   not a summary). Then continue straight into Phase 6 in the same turn - the
   approved plan is the authorization, so there is no gate between Phase 5 and
   Phase 6.

## Response protocol

State: the phase and slug, `status: "planning"` (or `"blocked"` at G5), the
preconditions result, the defaults chosen (folder, stack, version control),
the full checklist, and the artifact written. When blocked, state exactly which
precondition failed in `required_input` and tell the user to return to
**migration-planner**.

## Repository conventions

- Read the plan folder; never write to it.
- Write only inside `<slug>-migration/` (here: `.sdd/execution-checklist.json`
  and the folder itself).
- No code generation, no git action, no questions about stack or folder name.

Keep responses concise - show the full checklist, not a paraphrase of it.
