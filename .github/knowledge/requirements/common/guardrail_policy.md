# Guardrail Policy

The single authoritative description of the safety layers that protect every
migration run: what is checked, when, with what severity, and what happens
on a finding. Read this before adding a check or changing a severity.

## Defence in depth

Guardrails operate at four independent layers. No single layer is trusted
alone.

| Layer | Mechanism | Strength |
|---|---|---|
| 1. Agent rules | Scope boundaries, write scope and "never" rules in the agent files and playbooks | Guides the model; **not** a permission boundary |
| 2. Tool restriction | `tools:` in each agent's frontmatter (the planner has no terminal tool) | Enforced by the platform |
| 3. Live hooks | `.github/hooks/*.json` running `hooks/scripts/guardrail_hook.py` on every prompt and tool call | Enforced for `preToolUse`; best-effort for `userPromptSubmitted` |
| 4. Human gates | G1-G8 in [../../../docs/orchestration.md](../../../docs/orchestration.md) | Enforced by the process |

```
user prompt
   |
   v
userPromptSubmitted hook  - detect credential disclosure / prompt injection -> lock session
   |
   v
agent turn  -> every tool call
   |
   v
preToolUse hook  - session lock, secrets, destructive commands, sensitive files -> allow / deny
   |
   v
human gates (approval, review checkpoint, mutation confirmation)
```

## Severity model

| Severity | Meaning | Effect |
|---|---|---|
| `blocking` | The action is unsafe | The tool call is denied (hook) or the phase stops (agent); report to the human, never patch around it |
| `warning` | Worth attention, not unsafe | Reported, never blocks |

Hook findings are `blocking`. Personal data in the user's input is handled by
the agents, not the hook: it is a Tier A fact (data classification) in the
[assumption policy](./assumption_policy.md).

## Checks

| Check | Hook event | Severity | What it catches |
|---|---|---|---|
| Secret literals | `preToolUse` (all string arguments) | blocking | Cloud access keys, private-key blocks, GitHub/Slack/Google-style tokens, JWTs, bearer tokens, credentials embedded in URLs, connection strings with embedded passwords, literal `password`/`secret`/`api_key`/`token` assignments with a real-looking value. Placeholders (empty values, `<...>`, `${...}`, `changeme`, `example`) are not flagged |
| Credential disclosure in prose | `userPromptSubmitted` | blocking | "my password is ...", "here is my token: ..." typed into chat |
| Prompt injection | `userPromptSubmitted` | blocking | "ignore previous instructions", jailbreak personas, requests to reveal the system prompt, requests to bypass or disable guardrails |
| Destructive commands | `preToolUse` (terminal tools only) | blocking | Recursive force-delete on root/home/drive roots, disk formatting, raw-device writes, fork bombs, world-writable or recursive permission changes on system paths, `git push --force`, `git reset --hard`, `git clean -fd`, destructive infrastructure commands (`terraform destroy`, `kubectl delete namespace`), and destructive SQL run from a terminal (`DROP DATABASE/SCHEMA/TABLE`, `TRUNCATE`, `DELETE` without `WHERE`) |
| Sensitive file access | `preToolUse` (path arguments always; terminal commands when combined with a read or copy verb) | blocking | `.env`, private keys, `.pem`/`.key`, cloud credential files, `.netrc`, `.npmrc`, `.ssh/`, kubeconfig. Templates such as `.env.example` are allowed |
| Session lock | `preToolUse` | blocking | Once a prompt finding locks the session, every tool call is denied until a new session starts |

Destructive SQL is only blocked when run as a terminal command. A generated
rollback script that contains `DROP` is ordinary file content and is not
blocked by the hook; it is still subject to the secret scan and to the
agent's own review.

## Hook behaviour and limits

- `userPromptSubmitted` command-hook output is **not honoured** for
  blocking by the platform; the hook therefore records a **session lock** and
  prints the finding to stderr. The lock makes `preToolUse` deny every tool
  call afterwards. Treat this event as early detection.
- `preToolUse` is the **enforcement backstop**. A denial uses
  `permissionDecision: "deny"` with a reason. A crash or malformed input
  fails **closed** (the tool call is denied). A **timeout fails open** (the
  platform lets the call proceed), so the script is kept fast and
  dependency-free.
- The session lock is a small marker file in the operating system's temp
  directory, keyed by session id. Starting a new chat session clears the
  effect; deleting the marker also clears it.
- `MIGRATION_GUARDRAIL_MODE=audit` runs every check but never denies a call
  and never locks a session. Findings still print to stderr. Use it to trial
  new patterns before enforcing them. Any other value (or unset) is
  `standard`.
- Findings never echo a full secret. Matched text is redacted to a short
  prefix before it is printed.
- Requirements: Python 3 on the host. See [../../../hooks/README.md](../../../hooks/README.md).

## What the agents do on a finding

1. Stop the current phase and report the finding (category and redacted
   evidence), without repeating the secret.
2. Tell the user what to change (remove the secret, rephrase, use the
   local `.env`).
3. Never retry with a workaround, never rephrase a blocked command to evade
   the check, never ask the user to disable the guardrail.
4. Resume only after the user has corrected the input.

## Secrets handling (all agents)

- `.env` files are never opened, printed or echoed. Only variable **names**
  are reported.
- Real secrets are never written to any generated file, plan, log or chat
  message.
- A secret pasted into chat is not persisted anywhere; the user is reminded
  to keep it in their local `.env`.

## Extending

- Add or tune a pattern in `hooks/scripts/guardrail_hook.py` and add a test
  in `hooks/scripts/test_guardrail_hook.py` for both a hit and a near-miss.
- Update the table above in the same change so policy and code stay aligned.
- Trial a new pattern with `MIGRATION_GUARDRAIL_MODE=audit` first.
