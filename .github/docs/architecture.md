# Architecture

How the Migration Agent Kit is put together, why it is shaped this way, and
where its boundaries are. For the per-phase detail see
[agents_and_playbooks.md](./agents_and_playbooks.md); for gates, statuses and
resume behaviour see [orchestration.md](./orchestration.md).

## Objective

Give any team a repeatable, auditable way to run a migration of any kind
using **spec-driven development (SDD)**: a human-approved specification is
the contract, and the implementation is generated from it - not the other way
round.

## Design principles

| Principle | What it means here |
|---|---|
| **Specify, then implement** | The planner produces a plan; the executor builds only what the approved plan says. Neither does the other's job |
| **One approval, in the right place** | Humans approve the *plan*, once, with the risky assumptions listed in front of them. Not every micro-decision |
| **Assumption-first, ask-last** | Gaps become logged, risk-rated assumptions. Only a short list of genuinely unsafe unknowns is ever asked, in one batch |
| **Never invent environment facts** | Credentials, endpoints, identifiers and thresholds are placeholders, never guesses |
| **Evidence over assertion** | Reviews, checklists, traceability and build reports are shown, not summarised away |
| **Defence in depth** | Agent rules, tool restrictions, live hooks and human gates each catch what the others miss |
| **Least privilege** | The planner has no terminal. The executor writes only its project folder. Neither writes `.github/` |
| **Domain-neutral core, pluggable domains** | The common policies apply to every migration; domain packs add to them |
| **State lives in files** | Every phase's outcome is recorded in artifacts, so work resumes after any interruption |

## Lifecycle

```mermaid
flowchart TD
    U(["User request / requirement document"]) --> P1

    subgraph PLAN ["migration-planner (specification)"]
        P1["1 Intake"]
        P2["2 Discovery & Requirements"]
        P3["3 Strategy & Design"]
        P4["4 Self-Critic & Approval"]
        G4{"Explicit<br/>approval?"}
        P1 --> P2 --> P3 --> P4 --> G4
        G4 -- "feedback" --> P3
    end

    subgraph BUILD ["migration-executor (implementation)"]
        P5["5 Task Planning"]
        P6["6 Build & Verify"]
        G6{"Review<br/>checkpoint"}
        RF["Refinement loop"]
        P5 --> P6 --> G6
        G6 -- "changes" --> RF --> P6
    end

    G4 -- "approved" --> P5
    G6 -- "accepted" --> DONE(["Delivered project<br/>+ traceability + build report"])

    P1 -. "source/target unclear (G1)" .-> ASK(["Ask once"])
    P2 -. "blocking facts (G2)" .-> ASK
    P5 -. "plan unapproved / stale (G5)" .-> BACK(["Back to planner"])
    P6 -. "mutating a real system (G8)" .-> CONF(["Explicit confirmation"])

    classDef phase fill:#f6f8fa,color:#1f2328,stroke:#57606a,stroke-width:1px;
    classDef gate fill:#9a6700,color:#fff,stroke:#7d4e00,stroke-width:1px;
    classDef terminal fill:#1a7f37,color:#fff,stroke:#116329,stroke-width:1px;
    classDef stop fill:#cf222e,color:#fff,stroke:#a40e26,stroke-width:1px;
    class P1,P2,P3,P4,P5,P6,RF phase;
    class G4,G6 gate;
    class U,DONE terminal;
    class ASK,BACK,CONF stop;
```

## Components

| Component | Location | What it is | Who reads it, and when |
|---|---|---|---|
| **Agents** | `agents/` | Role, boundaries, gates and rules of each agent | The platform loads the selected agent every turn |
| **Playbooks** | `playbooks/` | Step-by-step instructions for one phase | The agent reads the playbook of the phase it is entering |
| **Knowledge: requirements** | `knowledge/requirements/` | Policies and rules (assumptions, plan quality, strategy, validation, rollback, guardrails, checklist, codebase standards) | Phase-scoped: each phase reads only what it needs |
| **Knowledge: context** | `knowledge/context/` | Facts: the migration-type catalog and domain-pack context | Phase-scoped |
| **Templates** | `templates/` | The shape of every artifact | Read before an artifact is written |
| **Prompts** | `prompts/` | Slash-command shortcuts | The user, to start common actions |
| **Hooks** | `hooks/` | Live guardrail screening of prompts and tool calls | The platform, on every prompt and tool call |
| **Registry** | `repos/` | Optional scoped facts about systems and repositories | Agents, only for registered systems the migration touches |
| **Docs** | `docs/` | Architecture, layouts, orchestration, customisation | People |

Keeping these separate is deliberate:

- **Agent files** change rarely and describe *who* and *what limits*.
- **Playbooks** describe *how*, one phase at a time, so context stays small.
- **Knowledge** describes *what is true* and *what must be done*, so
  organisations can change policy without touching agent behaviour.
- **Templates** make output consistent and machine-checkable.

## Artifact flow and ownership

```mermaid
flowchart LR
    subgraph PL ["migration-plans/&lt;slug&gt;/  (planner-owned)"]
        HJ["handoff.json<br/>state + approval"]
        MP["migration-plan.md<br/>specification"]
    end
    subgraph PR ["&lt;slug&gt;-migration/  (executor-owned)"]
        CODE["modules, config, tests, docs"]
        SDD[".sdd/<br/>checklist, traceability, build report"]
    end
    HJ -- "approved + plan_revision" --> SDD
    MP -- "phases PH-xx, VAL-xx, CFG-xx" --> CODE
    CODE --> SDD
```

The two folders never overlap. The executor reads the plan folder and never
edits it, so the specification cannot be silently rewritten to match the
code. The `plan_revision` recorded in the checklist lets anyone see which
version of the specification a build came from, and detects when the plan
has moved on.

## Safety layers

| Layer | Mechanism | Guarantees |
|---|---|---|
| 1 | Agent rules and playbooks | Guidance for the model; not a permission boundary |
| 2 | Tool restrictions in agent frontmatter | The platform enforces them |
| 3 | `preToolUse` hook | Platform-enforced denial of secrets, destructive commands and sensitive-file access |
| 3 | `userPromptSubmitted` hook | Best-effort detection; locks the session |
| 4 | Human gates G1-G8 | Process enforcement at the points that matter |

Full detail: [guardrail policy](../knowledge/requirements/common/guardrail_policy.md).

## Why these choices

| Choice | Reason |
|---|---|
| Two agents (planner and executor) | Separation of duties. The party that defines "done" is not the party that declares it. Each can carry a different tool set |
| Planner has no terminal | A planner that cannot run commands cannot accidentally migrate anything |
| Single approval before any build | Review effort goes where leverage is highest: the plan |
| Hybrid unknowns policy | Pure ask-first is slow and noisy; pure assume-first is unsafe for a few critical facts. Tiers give both |
| Placeholders for environment facts | Guessing a hostname or credential is how migrations hit the wrong system |
| `plan_revision` staleness check | An approval must refer to exactly the content that was approved |
| `.sdd/` delivery records | Traceability from requirement to code to test, preserved with the project |
| Dry-run and idempotency as standards | A migration must be safe to rehearse and safe to re-run after a failure |

## Limits

- Agent instructions guide behaviour; they do not guarantee it. Tool
  restrictions, hooks, least-privilege credentials and human review are what
  make the process safe.
- The hooks need Python 3 and a trusted workspace, and the prompt-event hook
  can only detect, not block.
- The kit specifies, generates and verifies. It does not replace validation
  against the real systems by the people who own them.
- It never claims vendor features, versions or prices. Verify those with the
  vendor's documentation.
