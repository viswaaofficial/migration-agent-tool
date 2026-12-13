# <Domain name> - Environment Map

<!--
  Template. Copy to .github/knowledge/context/<domain>/environment_map.md.
  Describes the environments involved and how they relate.
  Use generic labels; never real hostnames, account ids or secrets.
-->

## Environments

| Environment | Purpose | Data classification | Who may change it | Promotion from |
|---|---|---|---|---|
| <e.g. development> | <...> | <e.g. synthetic> | <role> | - |
| <e.g. test> | <...> | <...> | <role> | development |
| <e.g. production> | <...> | <...> | <role> | test |

## Rules

- Which environment a migration run may target by default: <e.g. development only>
- Which environments require explicit confirmation before any change (gate G8): <e.g. production>
- Change-window or freeze rules: <...>

## Notes

<Anything an agent must know to reason about environment differences.>
