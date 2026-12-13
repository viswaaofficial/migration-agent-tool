# <Domain name> - Domain Policy

<!--
  Template for a domain pack's policy. Copy to
  .github/knowledge/requirements/<domain>/<domain>_policy.md and fill in.
  Keep rules specific and testable. Delete guidance comments.
  Domain packs add to, and never contradict, the common policies in
  knowledge/requirements/common/.
-->

> Read by `migration-planner` in Phases 2-4 and by `migration-executor` in
> Phase 6 **only** when the migration's type or systems match this domain.

## Applicability

- Migration type id(s): `<catalog id, e.g. database>`
- Source systems covered: <generic names>
- Target systems covered: <generic names>

## Additional Tier A conditions

<Facts that must be asked once (see assumption_policy.md) because a wrong default is unsafe in this domain.>

| # | Condition | Why it cannot be assumed |
|---|---|---|
| D1 | <e.g. Whether in-place conversion of production data is permitted> | <...> |

## Default assumptions (Tier B)

| Topic | Default | Impact | Rationale |
|---|---|---|---|
| <e.g. Character set> | <value> | L/M/H | <...> |

## Non-negotiable rules

<Domain rules that every plan and every generated codebase must follow.>

- <Rule 1>
- <Rule 2>

## Required phases

<Phases this domain always requires, in order, with the module each maps to.>

| Phase | Mandatory? | Target module convention |
|---|---|---|
| <Assessment> | Yes | `<path convention>` |

## Domain validation checks

<Extra VAL-style checks this domain requires beyond validation_policy.md.>

## Domain rollback considerations

<Domain-specific constraints on rollback.>

## Preferred technology stack

<Language/framework/tooling the executor should use for this domain, and why. Overrides the generic default in codebase_standards.md.>

## Additional Phase 4 review checks

<Extra Self-Critic checks (see plan_quality_policy.md) specific to this domain.>

| # | Check | Blocking if... |
|---|---|---|
| D-Q1 | <...> | <...> |

## References

- Context: `knowledge/context/<domain>/`
- Registered systems: `repos/<name>.instructions.md`
