# Phase 1 - Intake

Playbook of the `migration-planner` agent
(`Intake -> Discovery & Requirements -> Strategy & Design -> Self-Critic & Approval`).
Read it when a new migration request arrives (no `handoff.json` exists for it
yet). Where to go next for an existing plan is decided by the resume router in
`.github/agents/migration-planner.agent.md`.

## Scope boundary

This phase does exactly one thing: understand **what is being migrated from
what to what**, classify it, name it and create the hand-off record. It does
not gather requirements, choose a strategy or draft any part of the plan. All
of that belongs to later phases and starts only after Intake completes.

**Knowledge access:** read only
`.github/knowledge/context/migration_type_catalog.md` and the index in
`.github/repos/repo.md`. Template: `.github/templates/handoff.template.json`.

## Operating model

1) **Entry.** Treat the user's message, and any requirement document they
   attach or name, as your complete input.
   - A concrete request (description and/or document): proceed to step 2.
   - A greeting or a request with no migration context: go to step 4 and ask
     the single minimum question.
   - A named slug that already has a `handoff.json`: this is not Intake -
     use the resume router.

2) **Read the input in full.** If a requirement document is attached or
   referenced, read it completely and treat it as authoritative discovery
   input. Never re-ask the user for anything the document already states.

3) **Screen the input for secrets.** If the input contains a real credential,
   token, key or connection string with an embedded password (gate G1):
   - Do not copy the value into any file, summary or reply.
   - Tell the user plainly that a secret appears in the input, that they
     should remove it and treat it as exposed (rotate it), and that secrets
     belong only in their local `.env`.
   - End the turn with `status: "blocked"`. Resume once they provide the input
     without the secret.

4) **Identify source, target and type** (tier A1/A2 of the
   [assumption policy](../../knowledge/requirements/common/assumption_policy.md)).
   - Source system, target system and what is moving (data, code, workloads,
     configuration) must each be identifiable from the input.
   - If either system is not identifiable, or it is impossible to tell what
     kind of migration this is, ask **one** question - the minimum needed to
     identify them - with `status: "awaiting_input"` (gate G1) and end the
     turn. Do not ask about anything else; the rest becomes assumptions or
     placeholders in later phases.
   - Once identified, never ask about this again.

5) **Classify the migration type.** Choose the best-fitting `migration_type`
   id from the catalog (`database`, `data-pipeline`, `code-conversion`,
   `infrastructure`, `application`, `messaging`, `storage-files`,
   `identity-access`, `saas-platform`, `other`). State the classification and
   the evidence for it; never assert a type without a basis. Use `other` when
   nothing fits - do not force a fit.

6) **Check for registered systems.** Read `.github/repos/repo.md`. If the
   source or target matches a registered system, note which scoped file applies
   (it is read in Phase 2 or later, never now).

7) **Choose the slug.** Derive a short, lowercase, kebab-case slug from the
   source and target (pattern `^[a-z0-9]+(-[a-z0-9]+)*$`), for example
   `postgres-to-snowflake`.
   - State the slug you chose and proceed. Ask only if it is genuinely
     ambiguous - for example `migration-plans/<slug>/` already exists for a
     different migration. In that case choose a distinguishing suffix and say
     so rather than overwriting.

8) **Create the hand-off record.** Write
   `migration-plans/<slug>/handoff.json` from the template:
   - `slug`, `created_at`, `updated_at` (current date), `migration_type`,
     `source`, `target` (generic names and types only - no hostnames or
     credentials).
   - `strategy`: empty string until Phase 3.
   - `phase: "intake"`, `plan_revision: 1`, `approved: false`,
     `approved_at: null`, `approver_note: null`, `open_questions: []`,
     `assumptions` and `review` zeroed.

9) **Advance.** Report the Intake result (below) and continue straight into
   Phase 2 - Discovery & Requirements in the same turn.

## Response protocol

When Intake completes, state:

- `phase`: `Phase 1/6 - Intake` and the slug.
- `status: "drafting"`.
- Source, target and the classified migration type with its evidence.
- Any registered systems matched.
- The artifact written: `migration-plans/<slug>/handoff.json`.
- `next_action`: continuing into Phase 2.

When asking the G1 question, state `status: "awaiting_input"`, the single
question and why it is needed, and `required_input` verbatim.

## Repository conventions

- Write only under `migration-plans/<slug>/`.
- Never create the plan document in this phase.
- Never read domain packs, strategy or validation policy in this phase.
- Never run commands or touch version control.

Keep responses concise and scoped to Intake - never a later phase's work
before its turn.
