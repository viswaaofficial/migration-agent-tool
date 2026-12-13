# <name> - System / Repository Instructions

<!--
  Template. Copy to .github/repos/<name>.instructions.md and fill in with
  verified facts, then add a row to .github/repos/repo.md.
  NEVER include credential values. Name variables or secret references only.
-->

> Read `.github/repos/repo.md` first if you have not already. This file is the
> scoped instruction set for this one system or repository - read only the
> specific items referenced below, never the whole thing.

## Purpose

<What this system or repository is, and which kinds of migration involve it.>

## Identity

| Field | Value |
|---|---|
| Exact name | <name as users refer to it> |
| Kind | System / Repository |
| Role in migrations | Source / Target / Reference |
| Environment(s) | <e.g. development, test, production> |
| Owner (role) | <team or role, not a person> |

## What you actually need (never scan beyond these)

| Item | Location / interface | Access | Notes |
|---|---|---|---|
| <e.g. schema definitions> | <path or interface> | Read-only | <...> |
| <e.g. job definitions> | <path or interface> | Read / write | <...> |

## Access and credentials (names only)

| Purpose | Variable or secret reference | Where it is obtained |
|---|---|---|
| <e.g. read-only access> | `<VARIABLE_NAME>` | <owning team / secrets manager> |

## Write path

<How changes may be made to this system or repository, if at all: required
approvals, review process, branch rules, change windows. State "Read-only" if
agents may never write here.>

- Preview before any change: <e.g. dry-run or diff first>
- Confirmation required before changing a real environment (gate G8): Yes

## Guardrails

<Specific safety rules for this system: protected branches, objects that must
never be altered, size limits, rate limits.>

## References

- Context pack: `.github/knowledge/context/<domain>/`
- Domain policy: `.github/knowledge/requirements/<domain>/`
