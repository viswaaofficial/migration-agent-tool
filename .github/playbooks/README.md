# playbooks/ - Per-Phase Instructions

The two agents ([`migration-planner`](../agents/migration-planner.agent.md) and
[`migration-executor`](../agents/migration-executor.agent.md)) carry a
migration through six phases. The detailed, step-by-step instructions of each
phase live here, one file per phase. An agent reads the playbook of the phase
it is **entering** (and only that one), so per-turn context stays small and
each phase keeps its own knowledge scope.

| Playbook | Agent | Phase | Scope |
|---|---|---|---|
| [migration-planner/phase-1-intake.md](./migration-planner/phase-1-intake.md) | planner | 1 - Intake | Identify source, target and type; screen for secrets; choose the slug; create `handoff.json` |
| [migration-planner/phase-2-discovery.md](./migration-planner/phase-2-discovery.md) | planner | 2 - Discovery & Requirements | Discovery summary, requirements, placeholders, Assumption Register; the single G2 question round |
| [migration-planner/phase-3-design.md](./migration-planner/phase-3-design.md) | planner | 3 - Strategy & Design | Strategy options, recommendation, codebase-shaped phased plan, traceability, verification, risks and rollback |
| [migration-planner/phase-4-review-approval.md](./migration-planner/phase-4-review-approval.md) | planner | 4 - Self-Critic & Approval | Full-knowledge review, plan finalisation, the approval gate (G3, G4) |
| [migration-executor/phase-5-task-planning.md](./migration-executor/phase-5-task-planning.md) | executor | 5 - Task Planning | Preconditions gate (G5), build-scope defaults, execution checklist |
| [migration-executor/phase-6-execution.md](./migration-executor/phase-6-execution.md) | executor | 6 - Build & Verify | Generation pass, placeholders, README, consistency check, review checkpoint (G6), G7/G8, refinement loop |

## Playbook structure

Every playbook uses the same shape so any phase can be read the same way:

1. **Title and trigger** - when the agent should read it.
2. **Scope boundary** - what the phase does, what it never does, and its
   knowledge access.
3. **Operating model** - numbered steps, including status handling and gates.
4. **Response protocol** - what the reply must state.
5. **Repository conventions** - write scope and "never" rules.

## Important

These files are **not** agents: they have no frontmatter and no `.agent.md`
suffix. They are plain instructions loaded with the agent's `read` tool. The
phase-to-playbook mapping, the resume router and the human gates are defined in
the agent files; gates, statuses and failure handling are summarised in
[../docs/orchestration.md](../docs/orchestration.md).

To add or change a phase, see
[../docs/customization_guide.md](../docs/customization_guide.md).
