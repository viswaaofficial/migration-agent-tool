# Rollback Policy

Applies to Phase 3 of `migration-planner` (designing rollback) and to
Phase 6 of `migration-executor` (documenting and, where specified,
implementing it). A migration plan without a credible way back is not
approvable.

## Principles

1. **Decide the way back before the way forward.** Rollback is designed in
   Phase 3, together with the strategy, not appended afterwards.
2. **Rollback matches the strategy.** The procedure is specific to the
   recommended strategy (see the table below), not generic boilerplate.
3. **Objective triggers.** Rollback starts on conditions defined in advance
   and tied to `VAL-xx` checks or measurable signals, not on judgement
   alone.
4. **Name the point of no return.** If any step is irreversible (a source is
   decommissioned, data is overwritten in place), the plan marks it, states
   what must be true before crossing it, and requires explicit sign-off.
5. **Source is not touched until proven.** Unless the plan states a different
   rule with justification, the source system remains intact and
   authoritative until the post-cutover monitoring window closes.
6. **Rehearse.** The plan includes a rollback rehearsal or dry-run step
   before cutover where the strategy allows one.

## Rollback by strategy

| Strategy (see [strategy_catalog.md](./strategy_catalog.md)) | Rollback procedure shape |
|---|---|
| Big-bang cutover | Redirect consumers back to the unchanged source; discard or quarantine target changes made after cutover; reconcile any writes made to the target during the window |
| Phased (wave) | Revert the current wave only; earlier waves stay unless a cross-wave defect is found |
| Parallel run | Switch consumers back; stop comparison; source never stopped |
| Incremental sync | Stop change capture; keep the source authoritative; decide how to handle changes applied only on the target |
| Strangler | Re-route the affected slice back to the legacy component |
| Blue/green | Switch traffic back to the previous environment; keep the new environment for diagnosis |
| Expand and contract | Stop before the contract step; remove the new structure if unused |

## What the plan's rollback section must contain

| Element | Content |
|---|---|
| Triggers | Objective conditions referencing `VAL-xx` or measurable signals |
| Decision owner | The role that decides (by role, not name) |
| Procedure | Ordered, concrete steps matching the strategy |
| Data handling | What happens to data written to the target or source after cutover |
| Point of no return | Which step, and the conditions to cross it |
| Time budget | How long rollback is expected to take, if stated (otherwise an assumption) |
| Verification | How to confirm the rollback succeeded (re-run the baseline checks) |

## What the executor produces

- `docs/rollback.md` in the generated project, matching the plan's rollback
  section step for step.
- A rollback script or module **only if** the plan specifies one. The
  executor does not invent automated rollback that the plan did not approve.
- README "Rollback procedure" section that links to `docs/rollback.md` and
  states the triggers.
- Any automated rollback step supports `--dry-run` and requires an explicit
  execute flag, per [codebase_standards.md](./codebase_standards.md).
