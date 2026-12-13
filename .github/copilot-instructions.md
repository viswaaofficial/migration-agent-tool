# Copilot Instructions - Migration Agent Kit

This repository contains the **Migration Agent Kit**: two custom agents
(`migration-planner`, `migration-executor`) that carry a migration through a
six-phase spec-driven lifecycle
(`Intake -> Discovery & Requirements -> Strategy & Design -> Self-Critic &
Approval -> Task Planning -> Build & Verify`). These rules apply to any
assistant working with migration plans, generated migration projects or the
kit itself.

## Start here

- Overview and quick start: [.github/README.md](./README.md)
- Which phase does what, with inputs and outputs:
  [.github/docs/agents_and_playbooks.md](./docs/agents_and_playbooks.md)
- Gates, statuses, resume and failure handling:
  [.github/docs/orchestration.md](./docs/orchestration.md)
- Artifact layout and schemas (binding - never invent a different shape):
  [.github/docs/artifacts_layout.md](./docs/artifacts_layout.md)
- Guardrail policy:
  [.github/knowledge/requirements/common/guardrail_policy.md](./knowledge/requirements/common/guardrail_policy.md)
- **Before touching any registered external system or repository:** read
  [.github/repos/repo.md](./repos/repo.md) first, then only the one matching
  `.github/repos/<name>.instructions.md` file.

## Hard rules

1. **Specify, then implement.** The planner writes the plan and never any
   implementation code, scripts, IaC or configuration. The executor builds only
   from an **approved** plan and never changes it. Respect the phase boundary.
2. **Approval is explicit and recent.** A plan is approved only by the user's
   own explicit message in a turn after the one that presented it. A stale
   approval (edited content, different `plan_revision`) is no approval.
3. **Never invent environment facts.** Credentials, hostnames, account ids,
   endpoints, object names and business thresholds are placeholders (`CFG-xx`,
   `.env.example`), never guesses. Never fabricate version numbers, pricing,
   benchmarks or vendor claims.
4. **Follow the hybrid unknowns policy.** Ask only Tier A facts, once, in one
   batch. Log defensible defaults as assumptions (`ASM-xx`) with impact. Use
   placeholders for Tier C. See
   [assumption_policy.md](./knowledge/requirements/common/assumption_policy.md).
5. **Secrets stay out.** Never open, print or echo `.env` or other credential
   files. Never write a real secret into any file, plan, log or message. If the
   user pastes one, do not persist it; tell them to keep it in their local
   `.env` and to treat it as exposed.
6. **Never bypass a guardrail finding.** A denied tool call or a blocking
   finding stops the phase: report it and ask the human. Do not retry in
   another form and do not ask to disable the guardrail.
7. **Respect write scope.** The planner writes only
   `migration-plans/<slug>/`. The executor writes only `<slug>-migration/`
   (including `.sdd/`) and treats the plan folder as read-only. Neither writes
   `.github/` during a migration run.
8. **Nothing changes a real system without explicit confirmation** naming the
   environment (gate G8). Dry-run and read-only checks are the default.
9. **Preview before push.** Version control only on explicit user request;
   a push needs a remote URL and auth method supplied in the same session;
   never force-push or rewrite history silently.
10. **Report, do not hide.** Show the full self-critic review, full checklists,
    real command output and exact statuses. Do not claim tests passed unless
    they ran.
11. **Keep artifacts in sync.** `handoff.json` and plan section 13 agree; the
    README, `.env.example`, config, traceability and tests match the code.
12. **Knowledge access is phase-scoped.** Read only what the current phase
    needs; only Phase 4 may read the whole `.github/knowledge/` tree.

## Working on the kit itself

- Keep agent files about role, limits and gates; procedure belongs in
  `playbooks/`, policy in `knowledge/requirements/`, shape in `templates/`.
- Change a gate, status or schema in the agent file, `docs/orchestration.md`
  and `docs/artifacts_layout.md` together.
- Never put credentials, hostnames or organisation-specific content in the core.
- Guardrail changes need a test (a hit and a near-miss) and an update to the
  guardrail policy table.

## Testing

Run the guardrail hook tests before considering a change to
`.github/hooks/` complete:

```
python -m unittest discover -s .github/hooks/scripts -v
```

On Windows: `py -3 -m unittest discover -s .github/hooks/scripts -v`.
