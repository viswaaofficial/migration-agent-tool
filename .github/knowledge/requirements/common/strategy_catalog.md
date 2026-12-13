# Strategy Catalog

Reference for Phase 3 of `migration-planner`. The planner picks 2 to 4
realistic options from this catalog (adapted to the migration), evaluates
them against the stated constraints, and recommends one. The catalog is
domain-neutral; domain packs add type-specific strategies.

Never present a strategy that the constraints in the plan already rule out
without saying why it is included. Never claim product-specific capabilities,
versions or prices here - say they must be verified with the vendor.

## Movement and cutover strategies

| Strategy | Description | Best when | Main risks | Rollback posture | Typical effort / risk |
|---|---|---|---|---|---|
| **Big-bang cutover** | Move everything in one window; switch consumers at once | Small scope, a tolerable downtime window, few integration points | Long outage if it fails; little room to learn | Return to the untouched source; only viable while the source stays intact and writable | Low-Medium / High |
| **Phased (wave) migration** | Migrate in ordered waves (by domain, tenant, dataset or component) | Large scope, separable units, a need to learn between waves | Temporary coexistence complexity; cross-wave dependencies | Roll back the current wave only | Medium / Medium |
| **Parallel run (dual-run)** | Run source and target side by side, compare results, then switch | High correctness requirements; results are comparable | Double operating cost; reconciliation effort; dual-write drift | Switch consumers back; source never stopped | High / Low |
| **Incremental sync (backfill + change capture)** | Bulk-load history, then continuously apply changes until cutover | Large volumes with a short allowable downtime | Change-capture gaps; ordering and late data; lag monitoring | Stop the sync; source remains system of record until the final switch | Medium-High / Medium |
| **Strangler (progressive replacement)** | Route functions or traffic to the new system piece by piece | Application and service migrations with clear seams | Long-lived routing layer; partial-state confusion | Route a slice back to the old system | Medium-High / Low-Medium |
| **Blue/green cutover** | Stand up a full target environment, validate it, switch traffic atomically | Environments are reproducible and traffic can be switched | Cost of a duplicate environment; data divergence during validation | Switch back to the previous environment | Medium / Low-Medium |
| **Expand and contract** | Add the new structure alongside the old, migrate users and data, then remove the old | Schema, contract or API changes that must stay backward compatible | Prolonged dual support; clean-up debt | Stop before the contract step; the old structure remains | Medium / Low |

## Transformation depth

| Approach | Description | Best when | Main risks |
|---|---|---|---|
| **Rehost (lift and shift)** | Move as-is with minimal change | Speed matters; the target is compatible | Carries over inefficiencies and technical debt |
| **Replatform** | Move with targeted changes to use the target's native services | A few changes unlock significant benefits | Scope creep beyond the targeted changes |
| **Refactor / re-architect** | Redesign for the target | The old design cannot meet the target-state goals | Highest effort; behavioural drift unless parity is tested |
| **Convert (code or schema translation)** | Mechanically or manually translate code, queries or schemas | Source and target use different languages or dialects | Semantic differences hidden behind syntactic equivalence |
| **Retire** | Do not migrate; decommission | The asset is unused or redundant | Hidden consumers |
| **Retain** | Leave in place | Migration cost exceeds benefit, or dependencies block it | Permanent coexistence |

## Choosing between options

Evaluate each shortlisted option against, in order:

1. **Hard constraints** - downtime window, consistency/freshness, compliance
   and data residency. An option that violates one is rejected unless the
   plan states why it is shown anyway.
2. **Risk and reversibility** - how much can go wrong, and how cheaply it
   can be undone.
3. **Effort and operating cost** - build effort, run cost during coexistence.
4. **Verifiability** - whether the option allows objective validation of
   correctness (see [validation_policy.md](./validation_policy.md)).
5. **Fit with stated or assumed team capability.**

## What the plan must state for each option

- Cutover style and data/asset movement mechanism.
- Transformation depth.
- Rollback posture (see [rollback_policy.md](./rollback_policy.md)).
- Pros, cons, effort (`L`/`M`/`H`) and risk (`L`/`M`/`H`).

## What the plan must state for the recommendation

- The option chosen, justified against the constraints in plan section 2.4
  and the assumptions in section 11.
- Why each rejected option was rejected.
- Which assumptions the recommendation depends on most (so reviewers know
  what to challenge).
