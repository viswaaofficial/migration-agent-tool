# knowledge/ - Reference Knowledge (not executable code)

Background knowledge the agents read while planning and building. Nothing
here is executable; it is guidance, policy and facts. Split into two kinds,
mirroring the SDD separation of *what is true* from *what must be done*.

## `context/` - facts about the world

| Path | Contents |
|---|---|
| [context/migration_type_catalog.md](./context/migration_type_catalog.md) | Common migration types, what to capture for each, typical phase sets, validation emphasis |
| [context/_template/](./context/_template/) | Blank templates for a domain pack's facts: system profile, environment map, connectivity |
| `context/<domain>/` | Domain packs added by your organisation (none ship with the kit) |

## `requirements/` - policies and rules

| Path | Contents |
|---|---|
| [requirements/common/assumption_policy.md](./requirements/common/assumption_policy.md) | The hybrid unknowns policy: Tier A (ask once), Tier B (assume and log), Tier C (placeholder) |
| [requirements/common/plan_quality_policy.md](./requirements/common/plan_quality_policy.md) | The Phase 4 Self-Critic checks and severity model |
| [requirements/common/strategy_catalog.md](./requirements/common/strategy_catalog.md) | Movement, cutover and transformation strategies and how to choose |
| [requirements/common/validation_policy.md](./requirements/common/validation_policy.md) | Validation categories, reconciliation, sign-off |
| [requirements/common/rollback_policy.md](./requirements/common/rollback_policy.md) | Rollback principles and per-strategy procedures |
| [requirements/common/guardrail_policy.md](./requirements/common/guardrail_policy.md) | Guardrail layers, hook checks and handling of findings |
| [requirements/common/checklist_policy.md](./requirements/common/checklist_policy.md) | Executor checklist ordering, statuses, consistency check |
| [requirements/common/codebase_standards.md](./requirements/common/codebase_standards.md) | What every generated migration project must contain |
| [requirements/_template/](./requirements/_template/) | Blank domain-policy template |
| `requirements/<domain>/` | Domain policies added by your organisation (none ship with the kit) |

## Knowledge access is phase-scoped

Reading everything every time wastes the agent's context and blurs
responsibility. Each phase reads only what it needs:

| Phase | Reads |
|---|---|
| 1 Intake | `context/migration_type_catalog.md`, `repos/repo.md` (index only) |
| 2 Discovery & Requirements | Phase 1 set + matching `context/<domain>/` and `requirements/<domain>/` + `assumption_policy.md` |
| 3 Strategy & Design | Phase 2 set + `strategy_catalog.md`, `validation_policy.md`, `rollback_policy.md` |
| 4 Self-Critic & Approval | The **entire** `knowledge/` tree (the one phase with full access) + `templates/` |
| 5 Task Planning | `checklist_policy.md`, `codebase_standards.md` |
| 6 Build & Verify | Phase 5 set + `guardrail_policy.md` + the one matching `repos/<name>.instructions.md`, only if the plan references a registered system |

## Building your own domain pack

1. Copy the three files in `context/_template/` into `context/<domain>/` and
   fill them in.
2. Copy `requirements/_template/domain_policy.template.md` into
   `requirements/<domain>/<domain>_policy.md` and fill it in.
3. Register the systems involved in [../repos/repo.md](../repos/repo.md).

Full walkthrough: [../docs/customization_guide.md](../docs/customization_guide.md).

## Rules for knowledge files

- Facts live in `context/`; rules live in `requirements/`. Do not mix them.
- Never put credentials, tokens, private keys or real environment identifiers
  in any knowledge file.
- Domain packs add to the common policies; they never silently contradict
  them. If a domain must differ, say so explicitly in the domain policy.
