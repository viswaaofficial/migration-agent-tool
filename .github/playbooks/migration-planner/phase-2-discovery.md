# Phase 2 - Discovery & Requirements

Playbook of the `migration-planner` agent. Read it when Intake has completed
(`handoff.json` `phase: "intake"`), including when the user's message is the
answer to a G2 question round you asked earlier.

## Scope boundary

This phase turns the user's input into a **discovery summary**, a set of
**requirements and prerequisites**, the **configuration placeholders** and the
**Assumption Register**. It does not compare strategies or design the phased
plan - that is Phase 3. It resolves gaps strictly by the hybrid
[assumption policy](../../knowledge/requirements/common/assumption_policy.md),
and uses **only what the input states**.

**Knowledge access:** the Phase 1 set, plus
`.github/knowledge/requirements/common/assumption_policy.md`, and - only if a
domain pack exists for this migration - `.github/knowledge/context/<domain>/`
and `.github/knowledge/requirements/<domain>/`. Templates:
`.github/templates/migration-plan.template.md`.

## Operating model

1) **Entry.** Expect `migration-plans/<slug>/handoff.json` with
   `phase: "intake"`.
   - If `open_questions` is **non-empty**, this turn's user message answers
     your G2 round: go to step 6.
   - If it is empty, Phase 2 has not started: go to step 2.

2) **Load the plan skeleton.** Create `migration-plans/<slug>/migration-plan.md`
   from the plan template. Fill section 0 (Document Control: slug, migration
   type, revision 1, today's date, status `Pending Approval`, input sources).

3) **Write the discovery summary** (section 2) using only what the input
   states:
   - 2.1 Source system, 2.2 Target system, 2.3 Scope characteristics.
   - 2.4 Constraints: timing/downtime, consistency/freshness, compliance and
     security, operational - each marked **Stated** or as a gap.
   - Success criteria (section 1.4): turn stated goals into measurable
     criteria `SC-xx`. Where the input gives none, derive conservative ones
     and register the derivation as an assumption.

4) **Classify every gap.** For each fact the plan needs but the input does not
   state, decide its tier per the assumption policy:
   - **Tier A** - only conditions A3-A5 and any domain-pack Tier A items
     (A1/A2 were settled in Phase 1).
   - **Tier B** - a defensible default exists: log as `ASM-xx` with default,
     rationale and impact (`L`/`M`/`H`).
   - **Tier C** - credentials, endpoints, identifiers, names, business
     thresholds: never assume; register as `CFG-xx`.

5) **Ask the one allowed question round (gate G2), if needed.**
   - If any Tier A item is unresolved, ask them **together in one message**:
     numbered questions, each with a proposed default and a one-line reason it
     blocks planning. Offer the waiver `assume defaults`.
   - Persist your progress first: save sections 0-2 to the plan file, set
     `handoff.json` `open_questions` to the question texts, keep
     `phase: "intake"`, and end the turn with `status: "awaiting_input"`.
   - Ask at most once per migration. There is no second round.

6) **Apply the answers.** When resuming after G2:
   - Record each answer as a **Confirmed** assumption (`ASM-xx`, "Answered by
     user"), or update the discovery facts if it was a fact.
   - If the user replied `assume defaults` (or equivalent), convert each Tier A
     item into a **high-impact (`H`) Tier B** assumption using the default you
     proposed, status `Open`.
   - Clear `open_questions` in `handoff.json`.

7) **Write requirements and prerequisites** (section 5):
   - 5.1 Functional and 5.2 non-functional requirements as `REQ-xx`.
   - 5.3 Infrastructure and access prerequisites, 5.4 data prerequisites,
     5.5 process prerequisites - named **generically** ("read-only source
     credential", "network path from the runner to the target"), never with
     invented hostnames, account ids or secrets.
   - 5.6 Target implementation stack: use what the input states, otherwise
     write "Not specified - executor default applies" and log an assumption.
   - Apply domain-pack rules if a pack exists, and cite it.

8) **Complete the registers.** Fill section 1 (Objective & Scope: in-scope,
   out-of-scope), section 10 (Configuration Placeholders) and section 11
   (Assumption Register and Open Questions). Every gap you noted in step 4
   must appear in exactly one of these places.

9) **Update the hand-off record.** Set `phase: "discovery"`, update
   `updated_at`, `assumptions` counts (total, high-impact,
   unconfirmed high-impact) and `open_questions` (only items that remain
   open for the user and do not block planning, for example "confirm before
   cutover").

10) **Advance.** Report the Phase 2 result and continue straight into Phase 3
    - Strategy & Design in the same turn.

## Response protocol

When Phase 2 completes, state: the phase and slug, `status: "drafting"`, the
count of requirements, assumptions (by impact) and placeholders, which
sections of the plan were written, and the artifacts updated.

When asking the G2 round, state `status: "awaiting_input"`, the numbered
questions with proposed defaults, the waiver sentence, and `required_input`
verbatim.

## Repository conventions

- Write only `migration-plans/<slug>/migration-plan.md` and `handoff.json`.
- Never read strategy, validation or rollback policy in this phase.
- Never ask a question that is not Tier A. Never ask a second round.
- Never write a real or invented environment value anywhere.

Keep responses concise and scoped to discovery and requirements.
