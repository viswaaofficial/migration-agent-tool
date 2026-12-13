# agents/ - Custom Chat Agents

Two agents carry a migration through the six-phase spec-driven lifecycle. They
are deliberately separate: **the one who specifies never implements, and the
one who implements never re-specifies.**

| Agent | Owns | Starts when | Never |
|---|---|---|---|
| [`migration-planner`](./migration-planner.agent.md) | Phases 1-4: Intake, Discovery & Requirements, Strategy & Design, Self-Critic & Approval | The user describes a migration or attaches a requirement document | Writes code, runs commands, touches version control |
| [`migration-executor`](./migration-executor.agent.md) | Phases 5-6: Task Planning, Build & Verify (+ refinement loop) | The user names an **approved** plan slug | Changes strategy or scope, edits the plan, builds from an unapproved plan |

```
migration-planner                                         migration-executor
Phase 1 -> Phase 2 -> Phase 3 -> Phase 4 --(approval)--> Phase 5 -> Phase 6 -> refinement
Intake     Discovery  Strategy   Self-Critic            Task       Build &
                      & Design   & Approval             Planning   Verify
```

Select one agent in the chat Agent dropdown. The planner offers a **Build the
approved plan** hand-off button that switches to the executor with the
conversation context; the executor offers **Return to planning** for changes
that alter the strategy or scope. The buttons only pre-fill a prompt - they do
not bypass any gate.

## What each agent file contains

| Section | Purpose |
|---|---|
| Frontmatter | Name, description, argument hint, tool list (least privilege: the planner has no terminal tool), hand-off button |
| Scope boundary | What the agent will and will not do, and its read/write scope |
| How this agent is organised | The phase-to-playbook table |
| Resume router | How the agent decides which phase to continue at from the recorded state |
| Human gates | Where a turn must end and wait for the user |
| Rules that hold in every phase | The binding, cross-phase rules |
| Response format | The status vocabulary and the fields every reply carries |

## Where the detail lives

- Per-phase step-by-step instructions: [../playbooks/](../playbooks/README.md)
- Which phase needs which input and produces what:
  [../docs/agents_and_playbooks.md](../docs/agents_and_playbooks.md)
- Gates, statuses, resume and failure handling:
  [../docs/orchestration.md](../docs/orchestration.md)
- Artifact layout and schemas: [../docs/artifacts_layout.md](../docs/artifacts_layout.md)

## Changing an agent

Keep agent files about **role, boundaries and gates**. Put step-by-step
procedure in a playbook, shared policy in `knowledge/requirements/common/`
and artifact shape in `templates/`. Update
[../docs/orchestration.md](../docs/orchestration.md) if you change a gate,
status or resume rule. See
[../docs/customization_guide.md](../docs/customization_guide.md).
