# knowledge/requirements/ - Policies and Rules

The rules agents must follow. One shared set in [common/](./common/) that
applies to every migration, plus optional domain packs that add to it.

## Common policies (apply to every migration)

| Policy | Governs |
|---|---|
| [assumption_policy.md](./common/assumption_policy.md) | What happens when the input is incomplete (Tier A/B/C) |
| [plan_quality_policy.md](./common/plan_quality_policy.md) | The Phase 4 review before approval |
| [strategy_catalog.md](./common/strategy_catalog.md) | Strategy options and how to choose |
| [validation_policy.md](./common/validation_policy.md) | Proving the migration correct |
| [rollback_policy.md](./common/rollback_policy.md) | Having a credible way back |
| [guardrail_policy.md](./common/guardrail_policy.md) | Safety layers and hook behaviour |
| [checklist_policy.md](./common/checklist_policy.md) | Executor task ordering and the consistency check |
| [codebase_standards.md](./common/codebase_standards.md) | What every generated project contains |

## Domain packs (organisation-specific)

One folder per domain: `requirements/<domain>/`, containing a
`<domain>_policy.md` built from
[_template/domain_policy.template.md](./_template/domain_policy.template.md).

Precedence when rules overlap: **domain policy** refines **common policy**.
A domain policy may add conditions, defaults, phases and checks; if it needs
to relax a common rule it must say so explicitly and give the reason.
