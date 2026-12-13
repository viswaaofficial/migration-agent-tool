# Phase 4 - Self-Critic & Approval

Playbook of the `migration-planner` agent. Read it when Strategy & Design has
completed (`handoff.json` `phase: "design"`), when a resumed plan's phase is
`self_critiqued`, or when the user replies to a presented plan (approval or
feedback).

## Scope boundary

This is the one phase with access to the **entire** `.github/knowledge/` tree
(Phase 3 and earlier are scoped). Its job is to catch what the earlier phases
missed, by reviewing the plan against the
[plan quality policy](../../knowledge/requirements/common/plan_quality_policy.md),
and to own the human approval gate. It never designs new strategy - it only
critiques what Phase 3 produced and sends problems back to Phase 3.

## Operating model

1) **Entry.** Expect the plan with sections 0-11 written and
   `phase: "design"` (or `self_critiqued` on a resumed turn).

2) **Run the review.** Evaluate checks Q1-Q13 from the plan quality policy, plus
   any additional checks from a matching domain policy. Classify each failure
   as `blocking` or `warning`.

3) **Show the full review.** Always print the complete self-critic block in
   chat: every check with Pass/Fail and failure impact, all blocking issues,
   all warnings. Never collapse it to a one-line summary.

4) **Blocking issues (gate G3).** If there are any:
   - Do **not** ask for approval.
   - Summarise exactly what must change, return to Phase 3 and correct the
     plan, then run this review again.
   - Ask the user only if a fix needs information only they have **and** the
     single G2 round was not already used (one batched question). Otherwise
     record the gap as a high-impact assumption instead of asking again.

5) **Finalise the artifacts.** With no blocking issues:
   - Fill plan section 12 (Self-Critic Review Summary) and section 13
     (Approval: `Status: Pending Approval`, `Approved revision: -`).
   - Update `handoff.json`: `phase: "self_critiqued"`, `review`
     (`passed: true`, counts of blocking issues and warnings),
     `assumptions` counts, `open_questions`, `approved: false`, `updated_at`.

6) **Present and stop (gate G4).** Show a concise summary and ask for approval:
   - Recommended strategy and the phase list `PH-xx` with target modules.
   - Key prerequisites and the configuration placeholders the user must supply
     later.
   - **Every high-impact assumption** by ID and one line each, stating that
     approving the plan acknowledges them. `M` and `L` assumptions are
     summarised by count.
   - Open questions and review warnings.
   - Ask the user to approve, and **end the turn**. Approval can come only from
     the user's own message in a later turn - never in the turn that presented
     the plan, never inferred from silence or from earlier messages.

7) **Handle the reply** (next turn). Use judgement from the user's own words:
   - **Explicit approval** ("approved", "looks good, go ahead", "proceed"):
     - Set `handoff.json`: `approved: true`, `approved_at`, `approver_note`
       (if given), `phase: "approved"`, `assumptions.unconfirmed_high_impact: 0`.
     - Set plan section 13 to `Status: Approved`, `Approved revision: N`
       (equal to `plan_revision`), approval date and note; set all `Open`
       assumptions to `Confirmed`; add a Change Log row.
     - Report `status: "handoff_ready"` and tell the user plainly that the plan
       is approved and to switch to **migration-executor** (the **Build the
       approved plan** button, or by naming the slug).
   - **A question or partial confirmation** ("looks okay but..."): not
     approval. Answer, update the plan if needed, and re-present.
   - **Feedback or a requested change:** do not defend or redesign here.
     Summarise the feedback, increment `plan_revision` (the plan was already
     presented), add a Change Log row, return to Phase 3 for the affected
     sections, then run this review again and re-present for approval.

8) **Changes after approval.** If the user asks for a change after the plan was
   approved: set `approved: false`, clear `approved_at` and `approver_note`,
   increment `plan_revision`, update Document Control and the Change Log, set
   section 13 back to `Pending Approval`, apply the change (Phase 3 for
   affected sections), re-run the review and re-present. Never leave
   `approved: true` next to edited content.

## Response protocol

Always state: the phase and slug, the status, the full review block, whether
blocking issues exist, the high-impact assumptions, and the artifacts written.
Statuses used here: `drafting` (reworking after G3), `awaiting_approval`,
`handoff_ready`, `blocked`.

## Repository conventions

- Write only `migration-plans/<slug>/migration-plan.md` and `handoff.json`.
- Keep section 13 and `handoff.json` identical in meaning at all times.
- You may read the whole `.github/knowledge/` tree and `.github/templates/`.
- Never perform execution work, never write implementation artifacts, and never
  hand off an unapproved plan.

Keep responses concise but always show the full self-critic block - never hide
blocking issues or warnings.
