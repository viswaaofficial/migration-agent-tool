# knowledge/context/ - Facts About the World

Facts agents need to reason correctly about a migration: what kinds of
migration exist, what systems look like, how environments relate and how they
are reached. **Facts only** - rules and decisions live in
[../requirements/](../requirements/).

## Shipped with the kit

- [migration_type_catalog.md](./migration_type_catalog.md) - classification
  reference used in Phase 1.
- [_template/](./_template/) - blank templates for building a domain pack.

## Domain packs (organisation-specific)

Create one folder per domain: `context/<domain>/`. A complete pack contains:

| File | Purpose |
|---|---|
| `system_profile.md` | Identity, characteristics, access model and conventions of the systems involved |
| `environment_map.md` | Environments, what each is for, and which need confirmation before change |
| `connectivity.md` | How systems are reached, generically, and how to verify read-only |

Templates: [_template/system_profile.template.md](./_template/system_profile.template.md),
[_template/environment_map.template.md](./_template/environment_map.template.md),
[_template/connectivity.template.md](./_template/connectivity.template.md).

Never include credentials, tokens or real hostnames/account ids. Describe
how access is obtained, not the access itself.
