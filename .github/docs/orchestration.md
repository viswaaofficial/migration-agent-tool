# Orchestration: Gates, State, Resume and Failure Handling

The kit has no orchestrator code. Orchestration is a **protocol** carried out
by the agents and recorded in files. This document defines that protocol:
the state each agent reads to know where it is, the human gates, the status
vocabulary, how work resumes, and what happens when something fails. See
[agents_and_playbooks.md](./agents_and_playbooks.md) for what each phase does
and [artifacts_layout.md](./artifacts_layout.md) for the files.

## 1. State lives in files

An agent never relies on conversation memory to know where a migration stands.
It reads the recorded state, announces it, and continues.

| Agent | State file | Field | Values |
|---|---|---|---|
| `migration-planner` | `migration-plans/<slug>/handoff.json` | `phase` | `intake`, `discovery`, `design`, `self_critiqued`, `approved` |
| `migration-executor` | `<slug>-migration/.sdd/execution-checklist.json` | `phase` | `checklist_generated`, `executing`, `delivered`, `refining` |

```mermaid
stateDiagram-v2
    [*] --> intake: Phase 1 complete
    intake --> discovery: Phase 2 complete
    discovery --> design: Phase 3 complete
    design --> self_critiqued: Phase 4 review passes
    self_critiqued --> approved: explicit approval (later turn)
    self_critiqued --> design: feedback
    approved --> design: change requested (approved=false, revision+1)
    approved --> [*]: hand off to executor
```

```mermaid
stateDiagram-v2
    [*] --> checklist_generated: Phase 5 (gate G5 passed)
    checklist_generated --> executing: Phase 6 starts
    executing --> delivered: consistency check passes, review presented (G6)
    delivered --> refining: user follow-up
    refining --> delivered: change applied and re-checked
```

## 2. Human gates

Every gate **ends the turn** and waits for the user.

| Gate | Agent / phase | Trigger | What the agent does | Resolved by |
|---|---|---|---|---|
| G1 | Planner / 1 | Source, target or type unidentifiable, or a real secret in the input | Asks the single minimum question, or asks the user to remove the secret. Status `awaiting_input` / `blocked` | The user's corrected or clarified input |
| G2 | Planner / 2 | Unresolved Tier A fact (data classification, irreversible source action, a hard constraint excluding a strategy class, domain-pack items) | Asks **one batched round** with proposed defaults and the `assume defaults` waiver. Status `awaiting_input` | The user's answers, or the waiver |
| G3 | Planner / 4 | Blocking review findings | Does **not** ask for approval; fixes in Phase 3 and reviews again | Resolution of the findings |
| G4 | Planner / 4 | Review passed | Presents the full review and plan summary, lists every high-impact assumption, asks for approval. Status `awaiting_approval` | The user's explicit approval in a **later** turn |
| G5 | Executor / 5 | Plan or `handoff.json` missing, `approved` not true, `Approved revision` != `plan_revision`, or the plan internally inconsistent | Stops, names the failed precondition, sends the user to the planner. Status `blocked` | A re-approved plan |
| G6 | Executor / 6 | Consistency check passed | Presents the generated project once. Status `done` | The user's review (accept, or request changes) |
| G7 | Executor / 6 | The user asks for version control | Local `git init` and one commit; a push only with a remote URL and auth method supplied in the same session; never a silent force-push | The user's explicit instruction |
| G8 | Executor / 6 | A command would change a source or target system | Asks for explicit confirmation naming the environment, every time | The user's explicit confirmation |

There is deliberately **no gate between Phase 5 and Phase 6**: the approved
plan is the authorization for the build.

## 3. Statuses

### `migration-planner`

| Status | Meaning |
|---|---|
| `drafting` | Working through a phase; usually continues into the next in the same turn |
| `awaiting_input` | Stopped at G1 or G2; `required_input` lists the questions |
| `awaiting_approval` | Review complete; waiting at G4 |
| `handoff_ready` | Approval recorded; switch to `migration-executor` |
| `blocked` | Cannot proceed (for example a secret in the input, or a guardrail finding) |

### `migration-executor`

| Status | Meaning |
|---|---|
| `blocked` | Gate G5 failed or a guardrail finding; `required_input` states what is needed |
| `planning` | Phase 5: gate, defaults and checklist |
| `generating` | Phase 6: working through checklist tasks |
| `done` | Delivered and presented at G6 |
| `refining` | Applying follow-up changes after delivery |

Every response also states `next_action`, `required_input` (empty unless
genuinely blocked or at G1/G2) and `artifacts`.

## 4. Resume and idempotency

- **Resume routers** in each agent file map the recorded state to the phase to
  continue at. A completed phase is never redone; an interrupted one is
  resumed.
- **Planner idempotency:** re-running a phase against the same input
  rewrites the same sections; `plan_revision` changes only when content
  changes after the plan has been presented.
- **Executor idempotency:** the checklist is the ledger. Resume from the first
  task that is not `done`/`skipped`; never silently redo a `done` task. Each
  generated phase is itself re-runnable by the codebase standards.
- **Staleness:** the executor records the `plan_revision` it built against.
  If the plan later moves to a higher revision, the executor reports it and
  rebuilds only the affected phases as new tasks.

## 5. Approval protocol

1. The planner presents the plan and **stops**. Approval cannot be given in
   the same turn the plan is presented.
2. Only an explicit, unambiguous statement counts ("approved", "looks good,
   proceed", "go ahead"). A question, or "looks okay but...", does not.
3. On approval the planner sets `approved: true`, `approved_at`,
   `approver_note`, `phase: approved`, writes `Status: Approved` and
   `Approved revision: N` in plan section 13, and marks open assumptions
   `Confirmed`. Approval acknowledges the listed high-impact assumptions.
4. Any later change to the plan reverts `approved` to `false`, increments
   `plan_revision` and re-runs review and approval. A stale approval never
   sits next to edited content.

## 6. Failure handling

| Situation | Behaviour |
|---|---|
| Guardrail finding (secret, destructive command, sensitive file, prompt injection) | Stop the phase, report category and redacted evidence, tell the user what to change. No workaround, no rephrasing to evade, no request to disable the guardrail |
| Hook denies a tool call | Treat as a guardrail finding; never retry the same action in another form |
| Required file missing or malformed (`handoff.json`, plan, checklist) | Report exactly which file and what is wrong; do not reconstruct state from memory. Planner: recreate from the template only at Phase 1. Executor: send to the planner |
| A build task fails | Mark it `failed` with the error text, report it, fix or retry once with a changed approach; if still failing, report and ask - never mark `done` falsely |
| Tests or tooling unavailable on the host | Record the exact reason in the build report; do not claim tests passed |
| Plan found inconsistent during build | Stop; send the user to the planner. The executor never patches the plan |
| Interrupted session | Resume from files via the resume router |
| Context lost between sessions | Nothing is lost that matters: the plan, hand-off and checklist carry the state |

## 7. Refinement and change management

After the G6 review the project is **live**: follow-up changes are normal.

| Change type | Handled by | How |
|---|---|---|
| Real configuration values | User | Placed only in the local `.env`/config; never written to generated files |
| Fix a module, adjust a mapping, add a check, rename something | Executor | Incremental edit; new checklist tasks; re-run affected consistency checks |
| Different strategy, scope or target system | Planner | A planning-level change: plan revision, re-approval, then an executor rebuild of affected phases |

## 8. Evidence and reporting

- The planner shows the full review block, the high-impact assumptions and the
  phase list, and records them in the plan and `handoff.json`.
- The executor reports one task at a time, then delivers a build report with
  the consistency-check result, defaults chosen and outstanding placeholders.
- Real run results (output, errors, exit status) are quoted, not paraphrased.

## 9. Guardrails

See the [guardrail policy](../knowledge/requirements/common/guardrail_policy.md)
and [hooks/README.md](../hooks/README.md) for the live hooks, session lock and
audit mode.
