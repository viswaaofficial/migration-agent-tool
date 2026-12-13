# <System name> - System Profile

<!--
  Template for a domain pack's context. Copy to
  .github/knowledge/context/<domain>/system_profile.md and fill in.
  Facts only, no rules (rules belong in knowledge/requirements/<domain>/).
  NEVER include credentials, secrets, tokens or private keys.
  Hostnames and account identifiers belong in a local, access-controlled
  place - refer to them generically.
-->

> Background knowledge for `migration-planner` and `migration-executor`.
> Read only when the migration involves this system.

## Identity

| Field | Value |
|---|---|
| System | <generic name> |
| Role | Source / Target / Both |
| Type | <e.g. relational database, object store, orchestration platform> |
| Owner (role) | <team or role, not a person> |

## Characteristics

- Versions in use: <if known; otherwise "Verify with owner">
- Typical data/asset volume: <...>
- Notable behaviours: <e.g. type quirks, limits, naming rules>
- Known constraints: <e.g. maintenance windows, rate limits>

## Access model

- How access is granted (generic): <e.g. read-only service account requested from the owning team>
- Network path: <e.g. via a private network from the runner host>

## Conventions

- Naming conventions: <...>
- Environment promotion path: <e.g. dev -> test -> production>

## Related files

- Environment map: `environment_map.md` (same domain folder)
- Connectivity: `connectivity.md` (same domain folder)
- Registered system file: `.github/repos/<name>.instructions.md`
