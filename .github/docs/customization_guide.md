# Customization Guide: Build Your Own Migration Platform

The kit ships a domain-neutral core. This guide shows how to turn it into your
organisation's platform: your systems, your rules, your standards - without
forking the agents' behaviour.

## What to customise, and where

| You want to... | Change | Notes |
|---|---|---|
| Teach the agents about your systems and environments | A **domain pack**: `knowledge/context/<domain>/` | Facts only |
| Add organisation-specific rules, defaults and checks | A **domain policy**: `knowledge/requirements/<domain>/` | Adds to the common policies |
| Record verified facts about a system or repository | A **registry entry**: `repos/<name>.instructions.md` | Names only, never credential values |
| Fix the technology stack for a domain | The domain policy's "Preferred technology stack" | Overrides the generic default |
| Tighten or relax generated-code standards | `knowledge/requirements/common/codebase_standards.md` | Also update the README template if sections change |
| Change what a plan or artifact looks like | `templates/` **and** `docs/artifacts_layout.md` | Change both together |
| Change a gate, status or resume rule | The agent file **and** `docs/orchestration.md` | Keep them identical |
| Add a shortcut | `prompts/<name>.prompt.md` | Copy an existing prompt |
| Tune safety screening | `hooks/scripts/guardrail_hook.py` and its tests | Update the guardrail policy table too |

## 1. Install the kit

1. Copy the `.github/` folder into the root of the repository where migrations
   will be planned and built (or merge it with an existing `.github/`).
2. Use a current VS Code with GitHub Copilot Chat that supports custom agents,
   and open the folder as a **trusted workspace**.
3. Select `migration-planner` or `migration-executor` in the chat Agent
   dropdown. The prompts appear as slash commands.
4. To enable the live guardrails, make sure Python 3 is available (see
   [../hooks/README.md](../hooks/README.md)) and run the hook tests once.

## 2. Create a domain pack

Do this when a migration type recurs in your organisation and you want the
agents to apply the same facts and rules every time.

1. Choose a short lowercase domain name, for example `warehouse-migration`.
2. Copy the three context templates into `knowledge/context/<domain>/`:
   `system_profile.md`, `environment_map.md`, `connectivity.md`. Fill them with
   verified facts. Use generic descriptions; never put credentials, tokens or
   private keys in any knowledge file.
3. Copy
   [domain_policy.template.md](../knowledge/requirements/_template/domain_policy.template.md)
   to `knowledge/requirements/<domain>/<domain>_policy.md` and fill in:
   - **Applicability** - which migration type ids and systems it covers.
   - **Additional Tier A conditions** - facts that are unsafe to assume in this
     domain (they join the single G2 question round).
   - **Default assumptions** - Tier B defaults with impact ratings.
   - **Non-negotiable rules**, **required phases**, **validation checks**,
     **rollback considerations**, **preferred stack**.
   - **Additional Phase 4 review checks** - they are added to Q1-Q13.
4. Mention the pack in `knowledge/README.md` so people can find it.
5. Test it: run `/new-migration` on a realistic request that matches the pack.
   Confirm the plan cites the pack's rules, asks only its Tier A items, and the
   Phase 4 review includes its checks.

Precedence: a domain policy **refines** the common policies. If it must relax a
common rule it says so explicitly and gives the reason.

## 3. Register systems and repositories

1. Copy [_template.instructions.md](../repos/_template.instructions.md) to
   `repos/<name>.instructions.md`.
2. Fill in identity, the exact items agents may need, credential **variable
   names**, the write path and guardrails.
3. Add a row to the index in [repo.md](../repos/repo.md).
4. Review it like code: agents will follow it literally.

## 4. Set organisation defaults

| Setting | Where | Example decisions |
|---|---|---|
| Which facts are Tier A | Domain policy | "In-place conversion of production data always needs an explicit decision" |
| Default assumptions and impact ratings | Domain policy | Character set, time-zone handling, retention |
| Reconciliation tolerances | Domain policy | Numeric tolerance, sampling rules |
| Environments needing confirmation | `context/<domain>/environment_map.md` | Production always requires G8 confirmation |
| Required stack and layout | Domain policy, plus `codebase_standards.md` | Language, test framework, folder conventions |

Anything you do not set stays an assumption the plan records for approval.

## 5. Change an artifact's shape

1. Edit the template under `templates/`.
2. Edit the matching schema or section list in
   [artifacts_layout.md](./artifacts_layout.md).
3. If a section number or identifier prefix changes, update every reference:
   the playbooks, the plan quality policy checks, the checklist policy and the
   prompts. Search the `.github/` folder for the old name.
4. Run a full sample migration to confirm the agents still produce a
   consistent plan and project.

## 6. Add or change a phase

1. Write or edit the playbook under `playbooks/<agent>/`, using the same five
   sections as the existing ones.
2. Update the owning agent file: the phase table, the resume router, and the
   human gates if a new gate is needed.
3. Update [orchestration.md](./orchestration.md) (state values, gates,
   statuses) and [agents_and_playbooks.md](./agents_and_playbooks.md).
4. If knowledge access changes, update the scoping table in
   [../knowledge/README.md](../knowledge/README.md).
5. Update the README lifecycle diagram and phase table.

Keep each phase to one clear responsibility and one scope boundary.

## 7. Add a prompt

1. Copy an existing file in `prompts/`.
2. Set `description`, `name`, `agent` and `argument-hint`.
3. Write numbered steps that name the phase(s), the files, and what must not
   change. Read-only prompts must say so.
4. Add a row to [../prompts/README.md](../prompts/README.md).

## 8. Tune the guardrails

1. Reproduce the case as a test in `hooks/scripts/test_guardrail_hook.py` (a hit
   **and** a near-miss).
2. Change the pattern in `guardrail_hook.py`.
3. Update the checks table in the
   [guardrail policy](../knowledge/requirements/common/guardrail_policy.md).
4. Trial with `MIGRATION_GUARDRAIL_MODE=audit`, then enforce.

## 9. Roll out to your organisation

Before sharing the customised kit:

- [ ] No credentials, tokens, hostnames or account identifiers in any file.
- [ ] Domain pack and registry entries reviewed by the system owners.
- [ ] Hook tests pass on the platforms your teams use.
- [ ] A sample migration was run end to end: plan, approval, build, review.
- [ ] The README names the owner, contributors and support contacts for the kit.
- [ ] A version label or changelog convention is agreed for changes to the kit.
- [ ] Teams know the gates: nothing is built before approval, and nothing
      changes a real system without confirmation.

## Do and do not

| Do | Do not |
|---|---|
| Keep agent files about role, limits and gates | Put procedure in agent files - use playbooks |
| Put facts in `context/` and rules in `requirements/` | Mix facts and rules in one file |
| Keep the common policies domain-neutral | Hard-code one organisation's systems into the core |
| Update docs and agents together | Change a gate in one place only |
| Add a test with every guardrail change | Loosen a guardrail without an explicit reason |
| Name credentials by variable | Store credential values anywhere in `.github/` |
