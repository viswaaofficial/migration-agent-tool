# <Domain name> - Connectivity

<!--
  Template. Copy to .github/knowledge/context/<domain>/connectivity.md.
  Describes HOW systems are reached, generically. Never real endpoints or credentials.
-->

## Connection methods

| System | Method | Authentication model | Required configuration (names only) |
|---|---|---|---|
| <source> | <e.g. native client over TLS> | <e.g. service account + secret from a secrets manager> | `SOURCE_ENDPOINT`, `SOURCE_CONNECTION_SECRET` |
| <target> | <...> | <...> | `TARGET_ENDPOINT`, `TARGET_CONNECTION_SECRET` |

## Network

- Path from the runner to each system: <generic description>
- Firewall or allow-list requirements: <generic description>

## Verification (read-only)

<How to confirm connectivity safely, without changing anything. The executor's environment/setup phase implements this.>

## Operational limits

- Rate limits / concurrency limits: <if known; otherwise "Verify with owner">
- Timeouts and retry guidance: <...>
