# Assumption Policy (Hybrid)

Applies to `migration-planner` in Phases 1-4 and to `migration-executor`
whenever it has to choose a default. This policy governs what an agent does
when the user's input does not state something it needs.

## Principle

The agents are **assumption-first, question-last**. A plan is drafted in one
pass from whatever the user provided. A gap becomes one of three things,
decided by its tier:

| Tier | Name | Handling | Visible to the user as |
|---|---|---|---|
| A | Blocking fact | Ask **once**, in a single batched round (gate G2) | `awaiting_input` with a numbered question list |
| B | Assumable | Apply a sensible default, log it, flag it for approval | A row in the plan's Assumption Register (`ASM-xx`) |
| C | Placeholder | Never assume; name it generically, the executor emits a placeholder | A row in the plan's Configuration Placeholders (`CFG-xx`) |

There is no field-by-field interrogation, and no second question round.

## Tier A - ask once

A gap is Tier A **only** when it is on this list. The list is deliberately
short; domain packs may add to it (see
[../_template/domain_policy.template.md](../_template/domain_policy.template.md)).

| # | Tier A condition | Why it cannot be assumed |
|---|---|---|
| A1 | The source system or the target system cannot be identified at all | No plan of any kind can be written |
| A2 | The migration type cannot be determined (not even `other`) | Phase set and validation approach depend on it |
| A3 | The request indicates personal, regulated or confidential data but states no classification or handling rule | A wrong default creates a compliance exposure |
| A4 | The request involves an irreversible action on the source (deletion, in-place conversion, decommissioning) and states no backup or retention rule | A wrong default can cause unrecoverable loss |
| A5 | A hard deadline, downtime limit or freshness requirement is stated that rules out an entire strategy class, and it conflicts with another stated constraint | The recommendation would be invalid |

A1 and A2 are asked in **Phase 1** (gate G1): the minimum question needed to
identify source, target and type - nothing more. A3-A5 are asked in
**Phase 2** (gate G2), batched together with any domain-pack Tier A items.

### How to ask

- One message, numbered questions, each with a **proposed default** the user
  can accept.
- State why each question blocks planning, in one line.
- Offer the waiver: *"Reply `assume defaults` and I will proceed using the
  proposed defaults, recorded as high-impact assumptions for your approval."*
- Never ask a second round. After the user answers (or waives), every
  remaining gap is Tier B or C.

### Waiver behaviour

When the user replies `assume defaults` (or equivalent), each Tier A item
becomes a **high-impact Tier B** assumption using the default that was
proposed. It is listed prominently at the approval gate.

## Tier B - assume, log, flag

A gap is Tier B when a sensible, defensible default exists and being wrong
would change a phase's design but not invalidate the plan.

Every Tier B assumption is a row in plan section 11.1 with:

| Field | Rule |
|---|---|
| ID | `ASM-01`, `ASM-02`, ... never reused |
| Assumption | One plain-language statement |
| Default applied | The concrete value or behaviour the plan used |
| Rationale | Why this default is the safest or most common choice |
| Impact | `L`, `M` or `H` per the table below |
| Status | `Open` until approval; `Confirmed` once approved; `Rejected` triggers a re-plan |

### Impact rating

| Rating | Meaning |
|---|---|
| H | If wrong, the strategy, scope, compliance posture or cost profile changes materially - the plan would need a new revision |
| M | If wrong, one or more phase designs or modules change, but the strategy holds |
| L | If wrong, only a tuning value changes (batch size, naming, log level) |

### Approval treatment

- At the approval gate (G4) the planner lists **every `H` assumption**
  explicitly and states that approving the plan acknowledges them.
- `M` and `L` assumptions are summarised by count with the register available
  in the plan.
- On approval, all `Open` assumptions become `Confirmed` and
  `handoff.json` `assumptions.unconfirmed_high_impact` is set to `0`.

## Tier C - placeholders, never assumptions

The following are **never** assumed, defaulted, guessed or invented, by any
agent, in any phase:

- Credentials, tokens, keys, passwords, certificates, connection strings.
- Hostnames, URLs, IP addresses, account/tenant/subscription identifiers.
- Real object, table, bucket, queue or repository names not given by the user.
- Business-specific thresholds and tolerances (reconciliation tolerances,
  SLA numbers, retention periods) when not stated.

Handling:

1. The planner refers to them **generically** in the plan ("read-only source
   credential", "target endpoint") and registers each in plan section 10 as a
   `CFG-xx` row.
2. The executor turns each `CFG-xx` into a commented entry in `.env.example`
   (secrets, endpoints) or the committed config layer (non-secret values)
   with an empty or example-only placeholder.
3. If a user pastes a real secret into the conversation, no agent writes it
   to any file. The agent reminds the user to place it only in their local
   `.env`. See [guardrail_policy.md](./guardrail_policy.md).

## Never fabricate

Independent of tier, an agent never invents version numbers, product
capabilities, pricing, benchmark figures or vendor claims. Where such a fact
matters, the plan says it must be **verified by the user against the
vendor's own documentation** and records it as an open question or
assumption.

## Executor defaults

The executor does not ask build-scope questions (see the executor agent). It
applies defaults and states them:

| Item | Default | Recorded in |
|---|---|---|
| Project folder | `<slug>-migration/` | Build report, README "Assumptions" |
| Technology stack | The plan's section 5.6; otherwise per [codebase_standards.md](./codebase_standards.md) | README "Assumptions" |
| Version control | None | Only on explicit user request (gate G7) |

## Extending this policy

Domain packs add Tier A conditions and domain-specific default tables in their
own `knowledge/requirements/<domain>/` folder. Keep this file domain-neutral.
