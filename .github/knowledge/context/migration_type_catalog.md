# Migration Type Catalog

A reference catalog of common migration types. The planner uses it in Phase 1
to classify the request (`migration_type` in `handoff.json`) and in Phases 2-3
to remember what each type typically needs. It is a **starting point**: it
names no vendor products and promises nothing about any specific tool.

When no type fits, use `other` and say so; do not force a fit.

For each type: what to capture in discovery, the typical phase set (adapt
names and order to the migration), and the validation emphasis.

## `database` - relational or document database to another database

| Aspect | Typical content |
|---|---|
| Capture | Engine and version (if stated), data volume, schema objects (tables, views, routines), constraints, data types needing conversion, change rate, downtime tolerance |
| Typical phases | Assessment/inventory -> environment and connectivity checks -> schema and type mapping -> bulk load -> incremental sync (if near-zero downtime) -> reconciliation -> cutover (+ rollback) -> monitoring |
| Validation emphasis | Row counts, checksums, constraint and referential integrity, query-result parity, performance |
| Frequent pitfalls | Type and precision differences, character-set handling, sequence/identity reset, time-zone semantics, hidden application dependencies |

## `data-pipeline` - ETL/ELT jobs, workflows, orchestration

| Aspect | Typical content |
|---|---|
| Capture | Job inventory, schedules, dependencies, inputs and outputs, SLAs, data quality rules |
| Typical phases | Inventory and dependency mapping -> environment setup -> logic conversion -> test-data parity runs -> parallel run -> cutover of schedules -> decommission |
| Validation emphasis | Output parity against the old pipeline, schedule and dependency ordering, idempotency, failure handling |
| Frequent pitfalls | Implicit ordering, undocumented side effects, timezone and calendar logic, retry semantics |

## `code-conversion` - language, framework or runtime conversion

| Aspect | Typical content |
|---|---|
| Capture | Source and target languages/frameworks, code size and module list, shared libraries, test coverage, behavioural contracts |
| Typical phases | Analysis and inventory -> mapping rules (constructs, libraries, types) -> conversion -> test conversion -> behavioural parity testing -> integration -> cutover |
| Validation emphasis | Functional parity on shared test inputs, test-suite parity, performance, static analysis |
| Frequent pitfalls | Semantic differences hidden behind syntactic equivalence (null handling, numeric types, ordering, concurrency), removed libraries |

## `infrastructure` - servers, networks, platforms, cloud/on-premises moves

| Aspect | Typical content |
|---|---|
| Capture | Workload inventory, dependencies, network topology, compliance zones, capacity, downtime tolerance |
| Typical phases | Discovery and dependency mapping -> landing-zone/environment setup -> replication or rebuild -> test and validation -> cutover waves -> decommission |
| Validation emphasis | Functional smoke tests, connectivity and access, performance baseline, security configuration diff |
| Frequent pitfalls | Hidden network dependencies, licensing, identity and secrets distribution, DNS cut-over timing |

## `application` - application or service replatforming

| Aspect | Typical content |
|---|---|
| Capture | Components, interfaces and consumers, state and session handling, configuration, deployment model |
| Typical phases | Assessment -> target environment -> adaptation -> integration testing -> progressive traffic shift (strangler) or switchover -> decommission |
| Validation emphasis | Contract and API parity, error-rate and latency comparison, rollback readiness |
| Frequent pitfalls | Undocumented consumers, state stored on local disk, configuration drift |

## `messaging` - queues, topics, streaming platforms, event buses

| Aspect | Typical content |
|---|---|
| Capture | Topic/queue inventory, producers and consumers, ordering and delivery guarantees, retention, schemas, throughput |
| Typical phases | Inventory -> target provisioning -> schema/contract mapping -> mirrored or dual publishing -> consumer migration -> producer migration -> decommission |
| Validation emphasis | Message count and offset reconciliation, ordering, duplicate/loss detection, lag |
| Frequent pitfalls | Consumer-group offset translation, ordering across partitions, schema compatibility |

## `storage-files` - object stores, file shares, archives

| Aspect | Typical content |
|---|---|
| Capture | Volume and object count, size distribution, metadata and permissions, retention rules, access patterns |
| Typical phases | Inventory -> target setup and permissions -> bulk copy -> incremental sync -> verification -> cutover of consumers |
| Validation emphasis | Object counts, checksums, metadata and permission parity |
| Frequent pitfalls | Many small files, long paths and special characters, metadata not carried across, permission model differences |

## `identity-access` - directories, identity providers, permissions

| Aspect | Typical content |
|---|---|
| Capture | Account and group inventory, role and permission models, federation, authentication flows, compliance requirements |
| Typical phases | Inventory -> role mapping -> pilot group -> staged account migration -> authentication switchover -> clean-up |
| Validation emphasis | Access parity (who can do what before and after), authentication success rates, audit trail |
| Frequent pitfalls | Privilege creep or loss, service accounts, orphaned accounts |

## `saas-platform` - business application or SaaS-to-SaaS moves

| Aspect | Typical content |
|---|---|
| Capture | Entities and record volumes, custom fields and workflows, integrations, attachments, historical data needs |
| Typical phases | Mapping of entities and fields -> configuration of the target -> test migration -> data load -> integration rewiring -> user cutover |
| Validation emphasis | Record counts and relationships, field-level mapping accuracy, workflow behaviour |
| Frequent pitfalls | Mapping of custom objects, relationship integrity, API limits, historical timestamps |

## `other`

Use when the migration fits none of the above. The planner states that the
type is `other`, derives the phase set from the request, and applies the
common policies in `knowledge/requirements/common/` unchanged.

## Adding your own types and domain packs

Organisations extend this catalog by adding a **domain pack**: a folder of
context under `knowledge/context/<domain>/` and a policy under
`knowledge/requirements/<domain>/`. See
[../../docs/customization_guide.md](../../docs/customization_guide.md) and the templates in
[_template/](./_template/).
