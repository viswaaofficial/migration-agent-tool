# prompts/ - Slash-Command Prompts

Reusable entry points for the most common actions, available as slash
commands in chat. Each one routes to the correct agent and tells it exactly
which phases to run. They are conveniences: everything they do can also be
asked in plain language.

| Prompt | Agent | Purpose | Changes files? |
|---|---|---|---|
| [new-migration.prompt.md](./new-migration.prompt.md) | `migration-planner` | Start a new plan from a description or attached document; runs Phases 1-4 and stops at the approval gate | Yes - `migration-plans/<slug>/` |
| [plan-status.prompt.md](./plan-status.prompt.md) | `migration-planner` | Report the lifecycle state of one or all plans | No |
| [validate-plan.prompt.md](./validate-plan.prompt.md) | `migration-planner` | Run the plan quality review and report findings | No |
| [build-migration.prompt.md](./build-migration.prompt.md) | `migration-executor` | Build the codebase for an **approved** plan; runs Phases 5-6 | Yes - `<slug>-migration/` |
| [consistency-check.prompt.md](./consistency-check.prompt.md) | `migration-executor` | Re-run the plan-to-code consistency check on a generated project | No (unless the user then asks for fixes) |

## Typical flow

1. `/new-migration <describe the migration>` - review the plan, approve it.
2. `/validate-plan <slug>` - optional independent re-check.
3. `/build-migration <slug>` - review the generated project.
4. `/consistency-check <slug>` - after any manual edit or refinement.
5. `/plan-status` - at any time, to see where each plan stands.

## Prompt file format

Each file has YAML frontmatter (`description`, `name`, `agent`,
`argument-hint`) followed by the instructions the agent receives. The
`agent` field selects which agent runs the prompt. To add your own, copy an
existing file and change those fields and the steps; see
[../docs/customization_guide.md](../docs/customization_guide.md).

The read-only prompts never modify files, advance a phase or record an
approval, and never replace the agents' own gates.
