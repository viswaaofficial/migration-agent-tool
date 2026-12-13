# hooks/ - Live Guardrail Hooks

Two repository hooks run the same screening in real time against every chat
turn and every tool call, independent of any migration phase. They are the
platform-enforced layer of the framework's
[guardrail policy](../knowledge/requirements/common/guardrail_policy.md).

| File | Event | Purpose |
|---|---|---|
| [guardrail-user-prompt.json](./guardrail-user-prompt.json) | `userPromptSubmitted` | Detect a credential typed into chat or a prompt-injection attempt; lock the session |
| [guardrail-pre-tool-use.json](./guardrail-pre-tool-use.json) | `preToolUse` | Enforce: deny tool calls that contain secrets, destructive commands or sensitive-file access, and every call once the session is locked |
| [scripts/guardrail_hook.py](./scripts/guardrail_hook.py) | both | The single implementation (Python 3, standard library only) |
| [scripts/test_guardrail_hook.py](./scripts/test_guardrail_hook.py) | - | Unit tests |

## Requirements

- **Python 3** on the machine that runs the agent. The configs call
  `python3` (bash) and `py -3` (PowerShell on Windows). If your environment
  uses another launcher, edit the `bash` / `powershell` command in the two
  JSON files.
- A **trusted workspace**: repository hooks run only in trusted folders.
- Hooks are executable code. Review the script before enabling it in your
  organisation.

## What is checked

| Check | Event | Outcome |
|---|---|---|
| Secret literals (access keys, private keys, tokens, JWTs, credentials in URLs, connection-string passwords, literal `password`/`secret`/`api_key`/`token` assignments) | `preToolUse` | Deny |
| Credential disclosure in prose, prompt injection, guardrail-bypass requests | `userPromptSubmitted` | Lock the session |
| Destructive terminal commands (recursive force-delete of critical paths, disk formatting, force push, hard reset, `terraform destroy`, namespace deletion, destructive SQL run from a terminal) | `preToolUse` | Deny |
| Sensitive files (`.env`, private keys, `.pem`/`.key`, cloud credential files, `.netrc`, `.npmrc`, `.ssh/`, kubeconfig); templates such as `.env.example` are allowed | `preToolUse` | Deny |
| Session lock marker present | `preToolUse` | Deny every tool call |

Placeholders (empty values, `<...>`, `${...}`, `changeme`, environment lookups)
are never flagged, so generated `.env.example` files and code that reads the
environment pass cleanly. Destructive SQL is blocked only when typed as a
terminal command; a rollback script containing `DROP` is ordinary file
content. Matched text is redacted before it is shown.

## Behaviour you should know

- **`userPromptSubmitted` cannot block the prompt itself** - the platform does
  not honour that event's output for blocking. The hook therefore writes a
  small lock marker in the operating system's temp directory
  (`migration-agent-kit-guardrail/<sessionId>.lock`) and prints the finding to
  stderr. `preToolUse` then denies every tool call in that session. Treat the
  prompt event as early detection and `preToolUse` as enforcement.
- **Clearing a lock:** start a new chat session, or delete the marker file.
- **Fail-closed on error, fail-open on timeout.** A crash or malformed
  `preToolUse` input denies the call. A timeout lets the call proceed under
  normal permissions, so the script is dependency-free and fast
  (`timeoutSec: 10`).
- **Audit mode:** set `MIGRATION_GUARDRAIL_MODE=audit` to run every check
  without ever denying a call or locking a session. Findings still print to
  stderr. Use it to trial changed patterns; leave it unset (or `standard`)
  for enforcement.
- The hook is a safety net, not a security boundary. Combine it with tool
  restrictions, least-privilege credentials and your organisation's controls.

## Run the tests

From the repository root:

```
python -m unittest discover -s .github/hooks/scripts -v
```

On Windows use `py -3 -m unittest discover -s .github/hooks/scripts -v`.

## Try it by hand

```
echo {"sessionId":"demo","toolName":"run_in_terminal","toolArgs":{"command":"git push --force origin main"}} | python .github/hooks/scripts/guardrail_hook.py --event preToolUse
```

A blocked call prints a JSON object with `permissionDecision: "deny"` and a
reason; an allowed call prints `{}`.

## Changing a rule

1. Edit the pattern in `scripts/guardrail_hook.py`.
2. Add a test for a hit **and** a near-miss in `scripts/test_guardrail_hook.py`.
3. Update the checks table in the
   [guardrail policy](../knowledge/requirements/common/guardrail_policy.md) in
   the same change.
4. Trial with `MIGRATION_GUARDRAIL_MODE=audit` before enforcing.
