# Plan Quality Policy (Self-Critic Checks)

Applies to Phase 4 of `migration-planner` (Self-Critic & Approval). Every
plan is reviewed against this policy **before** it is presented for approval.
The same checks are available on demand through the `validate-plan` prompt.

## Purpose

A plan is the contract the executor builds from. A weak plan produces a weak
codebase. Phase 4 therefore critiques the plan as a skeptical reviewer would:
it never adds new strategy, it only verifies that what Phase 3 produced is
complete, consistent, traceable and safe.

## Severity model

| Severity | Meaning | Effect |
|---|---|---|
| `blocking` | The plan cannot safely be approved | Do not ask for approval. Fix in Phase 3 (gate G3), then re-run the review |
| `warning` | Worth the user's attention, not unsafe | Present at the approval gate; never blocks |

## Checks

| # | Check | Blocking if... | Otherwise |
|---|---|---|---|
| Q1 | **Completeness** - every section of the plan template is present and populated (or explicitly "None"/"Not applicable") | Any mandatory section is missing or empty | - |
| Q2 | **Phase-to-module mapping** - every `PH-xx` names a concrete target module/file, entry criteria and exit criteria | Any phase lacks a target module or exit criteria | Warn on vague criteria |
| Q3 | **Traceability** - every `REQ-xx` appears in the matrix with a phase, module and validation check; every `PH-xx` is referenced by at least one requirement | A requirement has no phase or no validation | Warn on a phase with no requirement |
| Q4 | **Validation coverage** - every success criterion (`SC-xx`) is measured by at least one `VAL-xx`; every check has an objective pass criterion | A success criterion has no check, or a check has no objective pass criterion | Warn on subjective wording ("looks right") |
| Q5 | **Rollback coverage** - every phase that mutates the target or source has a corresponding rollback step; rollback triggers reference `VAL-xx` | A state-mutating phase has no rollback step | Warn when a trigger is non-objective |
| Q6 | **Consistency** - no contradictions across sections (strategy vs. phases, constraints vs. recommendation, success criteria vs. validation) | Any direct contradiction | Warn on terminology drift |
| Q7 | **Assumption hygiene** - every gap is registered; each assumption has default, rationale and impact; no undeclared assumption appears in prose | An undeclared assumption affects strategy or scope | Warn on a missing rationale |
| Q8 | **Placeholder hygiene** - no real or invented secret, hostname, account id or endpoint anywhere in the plan; each needed value has a `CFG-xx` row | Any real-looking secret or environment value | Warn on a `CFG` without a source |
| Q9 | **No implementation** - the plan contains no executable code, scripts, IaC or config files (short inline identifiers and command names excepted) | Executable content is present | - |
| Q10 | **No fabrication** - no invented versions, pricing, benchmarks or vendor claims | An unverifiable claim drives a decision | Warn when a claim is stated without a "verify with vendor" note |
| Q11 | **Strategy justification** - 2 to 4 options with pros/cons/effort/risk; the recommendation is justified against stated constraints and rejected options are explained | Fewer than two options or no justification | Warn if effort/risk ratings are missing |
| Q12 | **Safety** - irreversible actions on the source are gated by a stated backup/retention rule or a Tier A answer | An irreversible action has no safeguard | - |
| Q13 | **Sync** - `handoff.json` and plan section 13 agree (status, revision, approval) | They disagree | - |

## Review output (always shown in full)

The planner prints the review block in chat and records the same summary in
plan section 12 and `handoff.json` `review`:

- Each check: Q-number, name, Pass/Fail, and for failures the impact.
- **Blocking issues:** numbered list, or "None".
- **Warnings:** numbered list, or "None".
- Counts, written to `handoff.json` `review.blocking_issues` and
  `review.warnings`; `review.passed` is `true` only when there are no
  blocking issues.

Never collapse the review into a one-line summary.

## Rework loop

1. If there are blocking issues, do not request approval.
2. Return to Phase 3 and correct the plan. Do not change `plan_revision`:
   revisions are counted only after a plan has been presented to the user.
3. Re-run this review. Repeat until there are no blocking issues.
4. If a blocking issue needs information only the user has and the single
   G2 question round has not been used, ask it as one batched question
   (gate G2). If G2 was already used, record the gap as a high-impact
   assumption for the approval gate instead of asking again.

## Extending

Domain packs may add checks (for example "every table in scope has a type
mapping") in their own `knowledge/requirements/<domain>/` policy. Add them
to the Phase 4 review by listing them in that domain's policy file.
