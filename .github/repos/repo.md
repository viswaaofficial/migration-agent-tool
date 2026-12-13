# Systems and Repositories Registry

> **Read this file BEFORE any agent reads from or writes to a registered
> external system or repository.** It tells the agent exactly which scoped
> instruction file to consult. Read **only** that one file plus the specific
> target the migration actually needs - never scan an entire external
> repository or system "to see what is there". This is a context-management
> and safety rule, not a suggestion.

Registration is optional. A migration works without it; the registry simply
lets an organisation record durable, reviewed facts about systems and
repositories that its migrations touch repeatedly, so agents do not have to
re-derive them and cannot guess them.

## Index

| Name (exact) | Kind | Environment | Used for | Instruction file |
|---|---|---|---|---|
| _(none registered yet)_ | | | | |

Add one row per registered system or repository, linking to its scoped file
created from [_template.instructions.md](./_template.instructions.md). Keep
names exact and consistent with how users refer to them.

## Rules for agents

1. Identify which registered system(s) the current migration involves. The
   planner notes matches in Phase 1; the executor reads the scoped file only in
   Phase 6, and only if the approved plan references that system.
2. Open **only** that system's instruction file from the index above.
3. The instruction file names the exact files, paths or interfaces that matter
   and how they may be read or written. Follow it; do not go beyond it.
4. Never clone a whole repository, browse a whole directory tree, or query a
   whole system to explore. Use scoped, shallow or targeted reads only.
5. Never write to a registered system without the gates defined in the agent
   files (explicit approval, G8 confirmation for any change to a real system).
6. A system that is not registered is described only by what the user's input
   states. Do not infer facts about it.

## Credentials

Instruction files **name** the environment variables or secret references
required - they never contain values. A migration's `.env.example` lists the
same names as placeholders. If two registered systems need different
credentials, each file says which variable names it uses; never reuse one
system's credentials for another.

## How to register a system

1. Copy [_template.instructions.md](./_template.instructions.md) to
   `<name>.instructions.md`.
2. Fill in every section with facts a human has verified.
3. Add a row to the index table above.
4. Review the change like code: these files are instructions the agents will
   follow.
