# Migration Plan: <Source> to <Target>

<!--
  Template used by migration-planner (Phase 3 drafts, Phase 4 finalises).
  - Replace every <angle-bracket> value; delete these guidance comments in the final plan.
  - Never include credentials, hostnames, account ids or other real environment values.
    Name them generically and register them in section 10 as configuration placeholders.
  - Anything the input does not state is an assumption (section 11) or a placeholder (section 10).
-->

## 0. Document Control

| Field | Value |
|---|---|
| Slug | `<slug>` |
| Migration type | `<catalog id, e.g. database, code-conversion, infrastructure>` |
| Plan revision | `1` |
| Created | `<YYYY-MM-DD>` |
| Last updated | `<YYYY-MM-DD>` |
| Status | Pending Approval |
| Input sources | `<chat request / attached document names>` |

## 1. Objective & Scope

### 1.1 Objective

<One or two sentences: what is moving from where to where, and why.>

### 1.2 In scope

- <Asset / dataset / component class 1>
- <Asset / dataset / component class 2>

### 1.3 Out of scope

- <Explicit exclusion 1>

### 1.4 Success criteria

<Measurable, verifiable criteria. Each should be traceable to a validation check in section 8.>

| ID | Criterion | Measured by |
|---|---|---|
| SC-01 | <e.g. Row counts match between source and target for all in-scope tables> | VAL-01 |

## 2. Discovery Summary

### 2.1 Source system

<Type, version if stated, size/volume if stated, access method, notable characteristics.>

### 2.2 Target system

<Type, version if stated, capacity/limits if stated, access method.>

### 2.3 Scope characteristics

<Full vs. subset, structured vs. unstructured, historical vs. go-forward, volume, change rate.>

### 2.4 Constraints

| Constraint | Value | Origin |
|---|---|---|
| Timing / downtime window | <value or "Not stated"> | Stated / ASM-xx |
| Consistency / freshness | <value> | Stated / ASM-xx |
| Compliance / security | <value> | Stated / ASM-xx |
| Operational | <value> | Stated / ASM-xx |

## 3. Strategy Options Considered

| Option | Description | Pros | Cons | Effort | Risk |
|---|---|---|---|---|---|
| A. <name> | <cutover style, movement mechanism, rollback posture> | <...> | <...> | L/M/H | L/M/H |
| B. <name> | <...> | <...> | <...> | L/M/H | L/M/H |

<Provide 2 to 4 realistic options.>

## 4. Recommended Strategy & Justification

**Recommendation:** <Option name>

<Justify against the constraints in 2.4 and the assumptions in section 11. State why the rejected options were rejected.>

## 5. Requirements & Prerequisites

### 5.1 Functional requirements

| ID | Requirement |
|---|---|
| REQ-01 | <...> |

### 5.2 Non-functional requirements

| ID | Requirement |
|---|---|
| REQ-10 | <Performance, availability, security, auditability, ...> |

### 5.3 Infrastructure and access prerequisites

<Named generically, e.g. "read-only credential for the source", "network path from the runner to the target".>

### 5.4 Data prerequisites

<Snapshots, quiesce windows, schema freezes, data-quality baselines.>

### 5.5 Process prerequisites

<Approvals, change windows, stakeholder sign-offs.>

### 5.6 Target implementation stack

<Language/framework/tooling the executor must use. If not specified by the input, write "Not specified - executor default applies" and record an assumption.>

## 6. Phased Implementation Plan

<One block per phase. Each phase maps 1:1 to a module or script the executor will build.
 Adapt the phase set to the migration type (see knowledge/context/migration_type_catalog.md).>

### PH-01 - <Phase name>

| Field | Value |
|---|---|
| Objective | <...> |
| Key activities | <...> |
| Entry criteria | <...> |
| Exit criteria | <...> |
| Target module / file | `<repo-relative path in the generated project>` |
| Requirements covered | REQ-xx, REQ-yy |
| Validation checks | VAL-xx |

### PH-02 - <Phase name>

<Repeat the table.>

## 7. Traceability Matrix

| Requirement | Phase | Target module / file | Validation check |
|---|---|---|---|
| REQ-01 | PH-01 | `<path>` | VAL-01 |

<Every REQ must appear. Every PH must be referenced by at least one REQ.>

## 8. Verification & Validation Strategy

| ID | Check | Method | Pass criterion | Phase | Triggers rollback? |
|---|---|---|---|---|---|
| VAL-01 | <e.g. Row-count reconciliation> | <method> | <objective criterion> | PH-xx | Yes / No |

**Sign-off criteria:** <Who confirms, on what evidence.>

## 9. Risks & Rollback Plan

### 9.1 Risk register

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| RSK-01 | <...> | L/M/H | L/M/H | <...> |

### 9.2 Rollback procedure

<Concrete, ordered steps that match the recommended strategy.>

### 9.3 Rollback triggers

<Objective conditions that start the rollback, referencing VAL-xx identifiers.>

## 10. Configuration Placeholders

<Every credential, endpoint, identifier, threshold or name the plan could not pin down.
 The executor turns each row into an entry in .env.example or the config layer.>

| ID | Name (generic) | Purpose | Kind | Where it is typically obtained |
|---|---|---|---|---|
| CFG-01 | `SOURCE_CONNECTION_SECRET` | <...> | Secret | <e.g. secrets manager owned by the source team> |
| CFG-02 | `BATCH_SIZE` | <...> | Non-secret | <team decision> |

## 11. Assumption Register & Open Questions

### 11.1 Assumptions

| ID | Assumption | Default applied | Rationale | Impact | Status |
|---|---|---|---|---|---|
| ASM-01 | <statement> | <value> | <why this default> | L/M/H | Open / Confirmed / Rejected |

### 11.2 Open questions

| ID | Question | Why it matters | Needed by |
|---|---|---|---|
| Q-01 | <...> | <...> | Before approval / Before cutover |

<If there are none, write "None".>

## 12. Self-Critic Review Summary

| Check | Result |
|---|---|
| Completeness (all template sections populated) | Pass / Fail |
| Traceability (every REQ -> PH -> module -> VAL) | Pass / Fail |
| Consistency (no contradictions between sections) | Pass / Fail |
| No unresolved placeholders in prose (secrets, hostnames) | Pass / Fail |
| Rollback covers every phase that mutates state | Pass / Fail |

**Blocking issues:** <None / list>
**Warnings:** <None / list>

## 13. Approval

Status: Pending Approval
Approved revision: -
Approved at: -
Approver note: -

**High-impact assumptions acknowledged by approval:**
- <ASM-xx - one line each, or "None">

## 14. Change Log

| Revision | Date | Change | Reason |
|---|---|---|---|
| 1 | <YYYY-MM-DD> | Initial draft | - |
