# Migration Agent Kit

### A spec-driven migration framework for GitHub Copilot

Plan any migration as an approved specification, then generate the migration
codebase from it - with every assumption visible, every runtime secret a
placeholder, and every step traceable from requirement to code to test.

[Quick start](#quick-start) | [Facilities](#facilities-at-a-glance) | [How it works](#how-it-works) | [What is what](#what-is-what) | [Where to make changes](#where-to-make-changes) | [Customize it](#customize-it-build-your-own-platform) | [FAQ](#faq-and-troubleshooting) | [Documentation](#documentation-index)

---

## Overview

The Migration Agent Kit is a set of GitHub Copilot custom agents, playbooks,
policies, templates, prompts and guardrail hooks that carry a migration through
a **six-phase spec-driven development (SDD) lifecycle**. It is domain-neutral:
the same flow works for a database move, a data-pipeline conversion, a
language or framework conversion, an infrastructure or application
replatform, a messaging or storage move, an identity migration or a SaaS
transition.

Sample walkthrough: [Migration Agent Kit Demo Use Case](../Migration_Agent_Kit_Demo_Use_Case.docx).

Two agents do the work, deliberately kept apart:

| Agent | Role | Phases |
|---|---|---|
| **`migration-planner`** | Turns a request or requirement document into a reviewed, approved migration plan. **Never writes code.** | 1 Intake, 2 Discovery & Requirements, 3 Strategy & Design, 4 Self-Critic & Approval |
| **`migration-executor`** | Builds a complete, runnable, documented codebase from the **approved** plan and verifies it matches. **Never changes the plan.** | 5 Task Planning, 6 Build & Verify |

You approve the plan **once**. Nothing is built before that approval, and
nothing changes a real system without explicit confirmation.

## Why spec-driven development for migrations

Migrations rarely fail on the first line of code. They fail on what was never
written down.

| Typical failure | How the kit addresses it |
|---|---|
| Scope and success criteria are vague | Plans require measurable success criteria, each tied to a validation check |
| Assumptions are made silently | Every gap becomes a numbered, risk-rated assumption shown at approval |
| The rollback plan is an afterthought | Rollback is designed with the strategy; the review blocks a plan without it |
| The plan and the code drift apart | The executor builds 1:1 from the approved plan and proves it with a consistency check and a traceability record |
| An old approval covers new content | `plan_revision` ties an approval to exactly what was approved; edits revoke it |
| Secrets and hostnames leak into code | Environment facts are placeholders; live hooks screen secrets and dangerous commands |
| Nobody can tell what was decided, or why | Plan, hand-off state, checklist and build report persist with the project |

## Key capabilities

- **Two-agent separation of duties** - specification and implementation never
  blur.
- **Single, informed approval gate** - the full self-critic review and every
  high-impact assumption are in front of you before you approve.
- **Hybrid handling of unknowns** - safe facts are assumed and logged; only a
  short list of genuinely unsafe unknowns is asked, once, in one batch.
- **Codebase-shaped plans** - each plan phase maps to exactly one module the
  executor will build, with entry and exit criteria and validation checks.
- **Production-grade generated projects** - configuration layer, structured
  logging, dry-run by default, idempotent phases, tests, rollback document,
  `README.md`, `.env.example`, `.gitignore`.
- **Full traceability** - requirement to phase to module to validation, kept in
  the project under `.sdd/`.
- **Resumable by design** - state lives in files; any interrupted run resumes
  from the recorded phase.
- **Defence in depth** - agent rules, least-privilege tools, live guardrail
  hooks and human gates.
- **Extensible** - add domain packs, system registry entries, policies,
  templates and prompts without changing agent behaviour.

## Facilities at a glance

Everything the kit gives you, how you use it, and where it lives.

| Facility | What it gives you | How you use it | Lives in |
|---|---|---|---|
| **Planner agent** | Turns a request or document into a reviewed, approved migration plan (Phases 1-4) | Pick `migration-planner` in the chat Agent dropdown, or run `/new-migration` | [agents/migration-planner.agent.md](./agents/migration-planner.agent.md) |
| **Executor agent** | Builds, verifies and refines the migration codebase from an approved plan (Phases 5-6) | Pick `migration-executor`, click **Build the approved plan**, or run `/build-migration` | [agents/migration-executor.agent.md](./agents/migration-executor.agent.md) |
| **Hand-off buttons** | Switch between the agents with the conversation context pre-filled | Click the button shown under a reply (planner: **Build the approved plan**; executor: **Return to planning**) | `handoffs` in each agent's frontmatter |
| **Slash commands** | Five one-line shortcuts | Type `/` in chat: `/new-migration`, `/plan-status`, `/validate-plan`, `/build-migration`, `/consistency-check` | [prompts/](./prompts/README.md) |
| **Phase playbooks** | The exact procedure for each of the six phases | Automatic - the agent reads the playbook of the phase it enters | [playbooks/](./playbooks/README.md) |
| **Human gates G1-G8** | Defined points where the agent stops and waits for you | Automatic - you answer, approve, review or confirm | [docs/orchestration.md](./docs/orchestration.md) |
| **Unknowns policy (Tier A/B/C)** | Ask once, assume and log, or use a placeholder - never guess unsafe facts | Automatic; reply `assume defaults` to a question round to proceed on proposed defaults | [assumption_policy.md](./knowledge/requirements/common/assumption_policy.md) |
| **Strategy and migration-type catalogs** | Ready lists of cutover/transformation strategies and ten migration types, with typical phases | Automatic in Phases 1 and 3 | [strategy_catalog.md](./knowledge/requirements/common/strategy_catalog.md), [migration_type_catalog.md](./knowledge/context/migration_type_catalog.md) |
| **Self-critic review** | 13 quality checks on every plan before you are asked to approve | Automatic in Phase 4; run `/validate-plan <slug>` any time (report only) | [plan_quality_policy.md](./knowledge/requirements/common/plan_quality_policy.md) |
| **Validation and rollback policies** | Objective checks and a credible way back, designed into every plan | Automatic in Phases 3 and 6 | [validation_policy.md](./knowledge/requirements/common/validation_policy.md), [rollback_policy.md](./knowledge/requirements/common/rollback_policy.md) |
| **Artifact templates** | Consistent plan, hand-off, checklist, project README and `.env.example` | Automatic; edit them to change the output shape | [templates/](./templates/README.md) |
| **Resume and status** | Interrupted work continues from files, not from chat memory | Re-open the agent and name the slug; run `/plan-status` to see every plan's state | `handoff.json`, `.sdd/execution-checklist.json` |
| **Traceability, build report, consistency check** | Proof that the code matches the plan: requirement to phase to module to validation | Produced in Phase 6; re-run with `/consistency-check <slug>` | `<slug>-migration/.sdd/` |
| **Generated-code standards** | Dry-run first, idempotent re-runnable phases, config layer, logging, tests, rollback document | Automatic; tighten or relax them in the standards file | [codebase_standards.md](./knowledge/requirements/common/codebase_standards.md) |
| **Guardrail hooks** | Blocks secrets, destructive commands and sensitive-file access; locks a session after a credential or prompt-injection finding | Automatic when Python 3 is available; `MIGRATION_GUARDRAIL_MODE=audit` for trial runs | [hooks/](./hooks/README.md) |
| **Systems and repositories registry** | Durable, credential-free facts about systems your migrations touch | You register them; agents read only the matching entry | [repos/](./repos/repo.md) |
| **Domain packs** | Your organisation's facts, rules, defaults, required phases and stack for a kind of migration | You create them from blank templates | [knowledge/](./knowledge/README.md) |

## How it works

```mermaid
flowchart LR
    U(["Request or<br/>requirement doc"]) --> P1["1 Intake"]
    P1 --> P2["2 Discovery &<br/>Requirements"]
    P2 --> P3["3 Strategy &<br/>Design"]
    P3 --> P4["4 Self-Critic &<br/>Approval"]
    P4 -->|"explicit approval"| P5["5 Task<br/>Planning"]
    P5 --> P6["6 Build &<br/>Verify"]
    P6 --> R(["Review<br/>checkpoint"])
    R -->|"changes"| P6
    P4 -.->|"feedback"| P3

    classDef planner fill:#0969da,color:#fff,stroke:#0550ae;
    classDef executor fill:#1a7f37,color:#fff,stroke:#116329;
    classDef edge fill:#f6f8fa,color:#1f2328,stroke:#57606a;
    class P1,P2,P3,P4 planner;
    class P5,P6 executor;
    class U,R edge;
```

*Blue: `migration-planner`. Green: `migration-executor`.*

| Phase | What happens | Output |
|---|---|---|
| **1 Intake** | Identify source, target and migration type; screen for pasted secrets; choose the slug | `migration-plans/<slug>/handoff.json` |
| **2 Discovery & Requirements** | Discovery summary, requirements and prerequisites, configuration placeholders, Assumption Register | Plan sections 0, 1, 2, 5, 10, 11 |
| **3 Strategy & Design** | 2-4 strategy options, a recommendation, the phased plan mapped to modules, traceability, validation, risks and rollback | Plan sections 3, 4, 6, 7, 8, 9 |
| **4 Self-Critic & Approval** | Review against the plan quality policy; present; wait for explicit approval | Plan sections 12-14, `handoff.json` approved |
| **5 Task Planning** | Verify the plan is approved and current; fix build defaults; create the checklist | `.sdd/execution-checklist.json` |
| **6 Build & Verify** | Generate the codebase, consistency-check it, present it once, then refine on request | The project, README, `.sdd/` records |

### Human gates

| Gate | Where | The agent stops to... |
|---|---|---|
| G1 | Phase 1 | Ask the single minimum question if source/target are unclear, or have a pasted secret removed |
| G2 | Phase 2 | Ask **one batched round** of genuinely blocking facts (you may reply `assume defaults`) |
| G3 | Phase 4 | Fix blocking review findings itself, without asking you to approve a weak plan |
| G4 | Phase 4 | **Ask for your explicit approval** - recorded only from a later message |
| G5 | Phase 5 | Refuse to build an unapproved, stale or inconsistent plan |
| G6 | Phase 6 | Present the finished project once for your review |
| G7 | Phase 6 | Do version control only if you ask; never silently force-push |
| G8 | Phase 6 | Require explicit confirmation before anything changes a real system |

Details: [docs/orchestration.md](./docs/orchestration.md).

## Quick start

### Prerequisites

- **VS Code** with **GitHub Copilot Chat** that supports custom agents (use a
  current release).
- A **trusted workspace** (required for repository hooks).
- **Python 3** - only for the live guardrail hooks. The agents work without it,
  but the hooks will not run.
- Access to a Copilot model you are permitted to use for your organisation's
  data. Do not paste secrets into chat.

### Install

1. Copy this `.github/` folder into the root of the repository where you will
   plan and build migrations (merge with an existing `.github/` if you have
   one).
2. Open the folder in VS Code and trust the workspace.
3. *(Recommended)* Run the guardrail tests once:

   ```
   python -m unittest discover -s .github/hooks/scripts -v
   ```

   On Windows: `py -3 -m unittest discover -s .github/hooks/scripts -v`.

### Run your first migration

1. **Plan.** In Copilot Chat choose the **`migration-planner`** agent and
   describe the migration, or run the slash command:

   ```
   /new-migration Move our on-premises relational database to a cloud data warehouse. About 2 TB, nightly batch loads, 4-hour downtime window.
   ```

   You can also attach a requirement document. The planner runs Phases 1-4,
   may ask one batched question, and stops with a plan summary and the full
   review.
2. **Review.** Read `migration-plans/<slug>/migration-plan.md`. Pay particular
   attention to the **high-impact assumptions** and the **rollback plan**. Ask
   for changes in plain language; the planner updates the plan and
   re-presents it.
3. **Approve.** Reply with an explicit approval, for example
   `Approved - proceed`. The planner records it and tells you to switch to the
   executor.
4. **Build.** Choose **`migration-executor`** (or use the **Build the approved
   plan** button, or `/build-migration <slug>`). It verifies the approval,
   builds the project in one pass and presents it once.
5. **Configure.** Create your local `.env` from `.env.example` and fill in
   real values. **Never commit `.env` and never paste secrets into chat.**
6. **Rehearse.** Follow the project README: tests first, then each phase with
   `--dry-run`. Real runs require an explicit flag, and the executor asks for
   your confirmation before it runs anything that changes a real system.
7. **Refine.** Ask for fixes or extra checks. The executor edits
   incrementally and re-runs the consistency check. Use `/consistency-check
   <slug>` any time.

### What you will see

```
migration-plans/<slug>/
  migration-plan.md       specification (sections 0-14)
  handoff.json            phase, plan_revision, approval, assumptions, review

<slug>-migration/
  README.md               production-grade project documentation
  .env.example            every secret and runtime value as a placeholder
  .gitignore
  config/                 non-secret configuration
  <modules>               one per plan phase (PH-xx), config layer, runner
  tests/
  docs/                   rollback procedure and notes
  .sdd/
    execution-checklist.json   task-by-task build record
    traceability.md            requirement -> phase -> module -> validation
    build-report.md            consistency-check result and delivery summary
```

## How unknowns are handled

The kit never interrogates you field by field, and never guesses what is
unsafe to guess.

| Tier | What it covers | What happens |
|---|---|---|
| **A - Ask once** | Source/target unidentifiable; regulated data with no stated handling; irreversible actions on the source with no backup rule; hard constraints that exclude a strategy class; domain-pack items | One batched question round with proposed defaults. Reply `assume defaults` to proceed on them as high-impact assumptions |
| **B - Assume and log** | Everything with a defensible default | A row in the Assumption Register (`ASM-xx`) with default, rationale and impact; high-impact rows are listed at approval |
| **C - Placeholder** | Credentials, endpoints, identifiers, names, business thresholds | Never assumed. Named generically in the plan; the executor creates `.env.example`/config entries |

Policy: [knowledge/requirements/common/assumption_policy.md](./knowledge/requirements/common/assumption_policy.md).

## Safety and guardrails

| Layer | Mechanism |
|---|---|
| Agent rules | Scope boundaries, write scopes and "never" rules in every agent and playbook |
| Tool restriction | The planner has no terminal tool; neither agent writes `.github/` |
| Live hooks | `preToolUse` denies secrets, destructive commands and sensitive-file access; `userPromptSubmitted` detects credentials in chat and prompt injection, then locks the session |
| Human gates | Approval, review checkpoint, confirmation before touching real systems |

Secrets stay in your local `.env`. Agents never open, print or echo `.env`.
Set `MIGRATION_GUARDRAIL_MODE=audit` to trial the hooks without enforcement.
Details: [guardrail policy](./knowledge/requirements/common/guardrail_policy.md)
and [hooks/README.md](./hooks/README.md).

## Repository map

| Path | Contents |
|---|---|
| [agents/](./agents/README.md) | The two custom agents: role, boundaries, gates, resume router |
| [playbooks/](./playbooks/README.md) | Step-by-step instructions for each of the six phases |
| [knowledge/](./knowledge/README.md) | Policies (`requirements/`) and facts (`context/`): assumptions, plan quality, strategies, validation, rollback, guardrails, checklist, codebase standards, migration-type catalog, blank domain-pack templates |
| [templates/](./templates/README.md) | The shape of every artifact: plan, hand-off, checklist, project README, `.env.example` |
| [prompts/](./prompts/README.md) | Slash commands: `/new-migration`, `/plan-status`, `/validate-plan`, `/build-migration`, `/consistency-check` |
| [hooks/](./hooks/README.md) | Live guardrail hooks and their tests (Python 3, standard library only) |
| [repos/](./repos/repo.md) | Optional registry of systems and repositories your migrations touch |
| [docs/](./docs/architecture.md) | Architecture, agents and playbooks, orchestration, artifact layout, customization guide |
| [copilot-instructions.md](./copilot-instructions.md) | Repository-wide rules for any assistant working with migrations |

## What is what

### The kinds of part

| Part | In plain terms | Selectable in chat? | Who reads it |
|---|---|---|---|
| **Agent** | A Copilot persona with a fixed role, limits and tool set | Yes - Agent dropdown | The platform, every turn |
| **Playbook** | The step-by-step procedure for one phase | No | The agent, when it enters that phase |
| **Knowledge - requirements** | Rules and policies (what must be done) | No | Agents, phase-scoped |
| **Knowledge - context** | Facts about the world (what is true) | No | Agents, phase-scoped |
| **Template** | The blank shape of an artifact | No | Agents, before writing that artifact |
| **Prompt** | A reusable slash command that routes to an agent | Yes - type `/` | You |
| **Hook** | A script the platform runs automatically on every prompt and tool call | No | The platform |
| **Registry entry** | Verified, credential-free facts about one system or repository | No | Agents, only for matching systems |
| **Domain pack** | A context folder plus a policy that you own for one kind of migration | No | Agents, only when the migration matches |
| **Docs** | Explanations for people and maintainers | No | You |

### Terms and identifiers you will see

| Term | Meaning |
|---|---|
| **Slug** | The short kebab-case name of a migration, e.g. `postgres-to-snowflake`; it names both output folders |
| **Plan** | `migration-plans/<slug>/migration-plan.md`, the specification you approve |
| **Hand-off file** | `migration-plans/<slug>/handoff.json`, the machine-readable phase, revision and approval state |
| **Plan revision** | A counter that changes whenever an already-presented plan changes; an approval applies to exactly one revision |
| **Gate (G1-G8)** | A point where the agent stops for you: ask, approve, review or confirm |
| **Tier A / B / C** | Ask once / assume and log / placeholder only |
| **`REQ-xx`** | A requirement |
| **`PH-xx`** | A plan phase; maps to exactly one module in the generated project |
| **`VAL-xx`** | A validation check with an objective pass criterion |
| **`RSK-xx`** | A risk in the risk register |
| **`ASM-xx`** | An assumption in the Assumption Register (impact `L`, `M` or `H`) |
| **`Q-xx`** | An open question |
| **`CFG-xx`** | A configuration placeholder (secret or runtime value) that becomes an `.env.example` or config entry |
| **`T-xx`** | A task in the executor's checklist |
| **`.sdd/`** | The delivery records inside the generated project: checklist, traceability, build report |
| **Dry-run** | A phase mode that performs read-only checks and changes nothing |

### Which folders are framework and which are output

| Location | Kind | Created by |
|---|---|---|
| `.github/` | The kit itself (framework) | You install and customise it |
| `migration-plans/<slug>/` | Output: the specification and its state | `migration-planner` |
| `<slug>-migration/` | Output: the generated, runnable project | `migration-executor` |
| `.env` (inside the generated project) | Your local secrets | You, locally. Never committed, never read by an agent |

## Where to make changes

Not every file is meant to be edited the same way. Use this map.

### Zone 1 - Yours to change (intended customisation)

| I want to... | Change this | Also update |
|---|---|---|
| Teach the agents about my systems and environments | New `knowledge/context/<domain>/` files from [`_template/`](./knowledge/context/_template/) | Mention the pack in [knowledge/README.md](./knowledge/README.md) |
| Add my organisation's rules, defaults, required phases, checks or preferred stack | New `knowledge/requirements/<domain>/<domain>_policy.md` from the [domain template](./knowledge/requirements/_template/domain_policy.template.md) | - |
| Make an unsafe-to-assume fact always get asked | The domain policy's **Additional Tier A conditions** | - |
| Set default assumptions and impact ratings | The domain policy's **Default assumptions** | - |
| Register a system or repository the agents must treat carefully | New `repos/<name>.instructions.md` from [`_template.instructions.md`](./repos/_template.instructions.md) | A row in [repos/repo.md](./repos/repo.md) |
| Tighten or relax standards for generated code (dry-run, tests, layout, stack) | [codebase_standards.md](./knowledge/requirements/common/codebase_standards.md) | The [project README template](./templates/project-readme.template.md) if sections change |
| Change what the plan, hand-off, checklist or project README looks like | The file in [templates/](./templates/README.md) | The matching schema in [docs/artifacts_layout.md](./docs/artifacts_layout.md) and any playbook or policy that names the changed section |
| Add a shortcut command | New `prompts/<name>.prompt.md` | A row in [prompts/README.md](./prompts/README.md) |
| Tune what the guardrails block | [hooks/scripts/guardrail_hook.py](./hooks/scripts/guardrail_hook.py) | A test for a hit and a near-miss, and the table in the [guardrail policy](./knowledge/requirements/common/guardrail_policy.md) |
| Update the owner, contributors and support contacts | [Owner, contributors and support](#owner-contributors-and-support) at the end of this README | - |

### Zone 2 - Core contracts (change deliberately, and keep the files in sync)

| File | Defines | Change it together with |
|---|---|---|
| [agents/](./agents/README.md) | Each agent's role, limits, tools, gates and resume router | [docs/orchestration.md](./docs/orchestration.md) |
| [playbooks/](./playbooks/README.md) | The procedure of each phase | The owning agent's phase table and gates |
| [Common policies](./knowledge/requirements/README.md) (assumptions, plan quality, strategy, validation, rollback, checklist) | The rules every migration follows | The playbooks and templates that cite them |
| [docs/artifacts_layout.md](./docs/artifacts_layout.md) | File locations, owners, schemas, identifier prefixes | The templates, playbooks and checklist policy |
| [docs/orchestration.md](./docs/orchestration.md) | Gates, statuses, state values | The agent files and this README |

Keep agent files about role, limits and gates; procedure belongs in playbooks,
policy in `knowledge/requirements/`, shape in `templates/`.

### Zone 3 - Generated state (do not hand-edit; ask the agent)

| File | Why not to edit it by hand | To change it |
|---|---|---|
| `migration-plans/<slug>/migration-plan.md` and `handoff.json` | Approval is tied to `plan_revision`. A manual edit changes content without revoking approval, so the executor cannot detect it | Ask `migration-planner`; it revokes approval, increments the revision and re-presents |
| `<slug>-migration/.sdd/*` | These are the executor's progress and evidence records | Ask `migration-executor` in the refinement loop |
| Generated project code, README and `.env.example` | They are kept consistent with the plan by the consistency check | Ask `migration-executor` for an incremental change, or edit then run `/consistency-check <slug>` |
| `.env` | Holds real secrets | Edit locally only; never commit it, never paste it into chat |

In every zone: **never put credentials, tokens, hostnames or account
identifiers in any file under `.github/`**. Name variables, not values.

## Customize it: build your own platform

The core is generic on purpose. Make it yours by adding:

1. **A domain pack** - verified facts in `knowledge/context/<domain>/` and
   rules, defaults, required phases and checks in
   `knowledge/requirements/<domain>/`, from the blank templates.
2. **Registry entries** - scoped, credential-free instructions for the systems
   and repositories your migrations touch.
3. **Organisation standards** - stack, layout and quality rules in
   `codebase_standards.md` or a domain policy.
4. **Templates and prompts** - the artifact shapes and shortcuts your teams
   prefer.
5. **Guardrail tuning** - patterns and tests in the hook script.

Step-by-step, with a rollout checklist:
[docs/customization_guide.md](./docs/customization_guide.md).

## Example session (condensed)

> **You:** `/new-migration` Move our on-premises relational database to a
> cloud data warehouse. About 2 TB, nightly batch loads, 4-hour downtime
> window. The data includes customer personal information.
>
> **Planner - Phase 1/6, Intake:** Source: on-premises relational database.
> Target: cloud data warehouse. Type: `database`. Slug:
> `onprem-database-to-cloud-warehouse`. Continuing.
>
> **Planner - Phase 2/6, Discovery & Requirements** (`awaiting_input`): One
> blocking question. *(1) The data includes personal information but no
> handling rule was given. Proposed default: mask in lower environments,
> encrypt in the target, restrict by role.* Reply with your rule, or
> `assume defaults`.
>
> **You:** assume defaults
>
> **Planner - Phase 4/6, Self-Critic & Approval** (`awaiting_approval`): Review
> passed: 13 of 13 checks, 0 blocking issues, 2 warnings. Recommended
> strategy: incremental sync with a final cutover inside the downtime window.
> Phases PH-01 to PH-07, each mapped to a module. **High-impact assumptions:**
> ASM-02 (data-handling default), ASM-05 (rollback decision owner). Approve?
>
> **You:** Approved - proceed.
>
> **Planner:** `handoff_ready`. Switch to `migration-executor` with slug
> `onprem-database-to-cloud-warehouse`.

## FAQ and troubleshooting

**Can I use only the planner?**
Yes. The approved plan is a useful deliverable on its own.

**Can the executor start before the plan is approved?**
No. It checks `approved` and `plan_revision` and refuses otherwise.

**Does the kit run the migration?**
It generates the project, tests it and documents how to run it, with dry-run
as the default. Running against real systems is your decision, and the
executor asks for explicit confirmation naming the environment each time.

**Why was I asked questions?**
Only for facts that are unsafe to assume (Tier A), and only once. Reply
`assume defaults` to proceed on the proposed defaults.

**I need to change an approved plan.**
Ask the planner. It revokes the approval, increments `plan_revision`,
updates the plan, re-reviews and asks again. The executor then rebuilds only
the affected phases.

**Where do secrets go?**
Only in your local `.env`. Never in chat, never in generated files.

**Which language will the generated project use?**
The one in plan section 5.6. If the plan does not specify one, the executor
applies the default described in the codebase standards and records it in the
README.

**An agent does not appear in the dropdown.**
Check that the workspace is trusted, the files are under `.github/agents/`,
and the frontmatter has no errors (open the Chat customizations view).

**The hooks do not seem to run.**
Confirm Python 3 is installed and the launcher in the hook JSON matches your
environment, the workspace is trusted, and run the hook tests. See
[hooks/README.md](./hooks/README.md).

**A tool call was blocked.**
That is a guardrail finding. Read the reason, remove the secret or the
dangerous command, and start a new session if the session was locked. Do not
ask the agent to work around it.

**Can I use this for a non-data migration?**
Yes. See the [migration-type catalog](./knowledge/context/migration_type_catalog.md);
use `other` if nothing fits.

## Limitations and responsible use

- Agent instructions guide behaviour but do not guarantee it. Safety rests on
  tool restrictions, hooks, least-privilege credentials and human review.
- The kit does not replace validation against your real systems by the people
  who own them.
- It never asserts vendor features, versions or pricing; verify them in the
  vendor's documentation.
- Review every generated artifact before acting on it. You remain accountable
  for what is run against your systems.
- Do not place credentials, personal data or other sensitive values in chat,
  plans or generated files.

## Documentation index

| Document | Read it to... |
|---|---|
| [docs/architecture.md](./docs/architecture.md) | Understand the design, components and safety layers |
| [docs/agents_and_playbooks.md](./docs/agents_and_playbooks.md) | See what each phase needs, reads and writes |
| [docs/orchestration.md](./docs/orchestration.md) | Understand gates, statuses, resume and failure handling |
| [docs/artifacts_layout.md](./docs/artifacts_layout.md) | Know every file, owner and schema |
| [docs/customization_guide.md](./docs/customization_guide.md) | Adapt the kit to your organisation |
| [knowledge/README.md](./knowledge/README.md) | Find policies, catalogs and templates for domain packs |
| [hooks/README.md](./hooks/README.md) | Operate and tune the guardrail hooks |

## Contributing

Improvements are welcome. To keep the kit coherent:

1. Read [docs/customization_guide.md](./docs/customization_guide.md) and the
   relevant section of [docs/orchestration.md](./docs/orchestration.md).
2. Keep agent files about role, limits and gates; put procedure in playbooks,
   policy in `knowledge/requirements/`, shape in `templates/`.
3. Change code, docs and tests together. A guardrail change needs a test (a
   hit and a near-miss) and an update to the guardrail policy table.
4. Run the hook tests before proposing a change.
5. Never add credentials, hostnames, account identifiers or
   organisation-specific content to the core.

## Version

**1.0** - first release. When you customise the kit, record your adopted
version and changes in your own changelog.

## Owner, contributors and support

| Role | Name | Contact |
|---|---|---|
| Kit owner | Harsh Arora | [harsh_arora@epam.com](mailto:harsh_arora@epam.com) |
| Contributor | Viswaa Ramasubramanian | [viswaa_ramasubramanian@epam.com](mailto:viswaa_ramasubramanian@epam.com) |
| Contributor | Saikrishna V | [saikrishna_v@epam.com](mailto:saikrishna_v@epam.com) |
| Contributor | Adithya P | [adithya_p@epam.com](mailto:adithya_p@epam.com) |

**Support:** all contributors act as the support channel. Contact any of them
for questions, issues or change proposals; the kit owner coordinates
decisions on the kit's direction.
