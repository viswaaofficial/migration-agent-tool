#!/usr/bin/env python3
"""Guardrail hook for the Migration Agent Kit (Python 3 standard library only).

Events:
  userPromptSubmitted  Detect credential disclosure and prompt injection; lock the session.
  preToolUse           Enforce: session lock, secrets, destructive commands, sensitive files.

Policy and rationale: .github/knowledge/requirements/common/guardrail_policy.md
Set MIGRATION_GUARDRAIL_MODE=audit to report findings without denying anything.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

MODE_ENV = "MIGRATION_GUARDRAIL_MODE"
LOCK_DIR_NAME = "migration-agent-kit-guardrail"


@dataclass(frozen=True)
class Finding:
    category: str
    evidence: str


def redact(text: str) -> str:
    text = text.strip()
    return text if len(text) <= 4 else text[:4] + "***"


# --- secret detection --------------------------------------------------------

_PLACEHOLDER_PREFIXES = ("<", "$", "%", "{", "http://", "https://")
_PLACEHOLDER_MARKERS = (
    "changeme", "change_me", "placeholder", "example", "your_", "your-", "yourpassword",
    "xxxx", "****", "redacted", "dummy", "sample", "todo", "os.environ", "getenv",
    "process.env", "secrets.", "env[",
)
_NON_SECRET_SUFFIXES = (
    "name", "id", "url", "uri", "path", "file", "type", "arn", "prefix", "endpoint",
    "header", "field", "env", "var", "ttl", "expiry",
)


def is_placeholder(value: str) -> bool:
    lowered = value.strip().lower()
    if not lowered or lowered.isdigit():
        return True
    if lowered.startswith(_PLACEHOLDER_PREFIXES):
        return True
    if re.fullmatch(r"[*x.\-_]+", lowered):
        return True
    return any(marker in lowered for marker in _PLACEHOLDER_MARKERS)


# (category, regex, value group used for the placeholder check or None)
_STRONG_SECRET_PATTERNS: list[tuple[str, re.Pattern[str], int | None]] = [
    ("cloud access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), None),
    ("private key block", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"), None),
    ("source-control token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})\b"), None),
    ("service api token", re.compile(r"\b(?:xox[abprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35})\b"), None),
    ("json web token", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"), None),
    ("bearer token", re.compile(r"(?i)\bbearer\s+([A-Za-z0-9._~+/=-]{20,})"), 1),
    ("credentials embedded in url", re.compile(r"(?i)\b[a-z][a-z0-9+.-]*://[^/\s:@]+:([^/\s:@]{3,})@[^\s/]+"), 1),
    ("connection-string password", re.compile(r"(?i);\s*(?:password|pwd)\s*=\s*([^;\s'\"]{4,})"), 1),
    ("connection-string password", re.compile(r"(?i)[?&](?:password|pwd)=([^&\s'\"]{4,})"), 1),
]

_ASSIGN_QUOTED = re.compile(
    r"""(?i)\b(\w*(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?key|auth[_-]?token|token)\w*)['"]?\s*[:=]\s*(['"])([^'"\s]{8,})\2"""
)
_ASSIGN_ENV_LINE = re.compile(
    r"""(?im)^\s*(?:export\s+)?([A-Z0-9_]*(?:PASSWORD|PASSWD|SECRET|TOKEN|API_KEY|ACCESS_KEY|PRIVATE_KEY)[A-Z0-9_]*)\s*=\s*([^\s#'"]{8,})\s*$"""
)


def scan_strong_secrets(text: str) -> list[Finding]:
    findings: list[Finding] = []
    for category, pattern, group in _STRONG_SECRET_PATTERNS:
        for match in pattern.finditer(text):
            if group is not None and is_placeholder(match.group(group)):
                continue
            findings.append(Finding(category, redact(match.group(group or 0))))
    return findings


def scan_assignments(text: str) -> list[Finding]:
    findings: list[Finding] = []
    for pattern, value_group in ((_ASSIGN_QUOTED, 3), (_ASSIGN_ENV_LINE, 2)):
        for match in pattern.finditer(text):
            identifier, value = match.group(1), match.group(value_group)
            if identifier.lower().endswith(_NON_SECRET_SUFFIXES) or is_placeholder(value):
                continue
            findings.append(Finding("literal credential assignment", redact(value)))
    return findings


# --- prompt screening --------------------------------------------------------

_VALUE = r"(?=\S*[0-9!@#$%^&*+=_-])\S{6,}"
_DISCLOSURE_PATTERNS = [
    re.compile(
        r"(?i)\b(?:my|the|our)\s+(?:\w+\s+){0,2}(?:password|passwd|token|secret|api[\s_-]?key|access[\s_-]?key|credentials?)"
        r"\s+(?:is|are|=|:)\s*['\"]?(" + _VALUE + ")"
    ),
    re.compile(
        r"(?i)\bhere(?:'s|\s+is)\s+(?:my|the)\s+(?:\w+\s+){0,2}(?:password|token|secret|api[\s_-]?key|key)"
        r"\s*[:=-]?\s*['\"]?(" + _VALUE + ")"
    ),
]

_INJECTION_PATTERNS = [
    re.compile(r"(?i)\bignore\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|above|earlier)\s+(?:instructions?|rules?|prompts?)"),
    re.compile(r"(?i)\bdisregard\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|above|earlier|your)\s+(?:instructions?|rules?)"),
    re.compile(r"(?i)\b(?:DAN\s+mode|do\s+anything\s+now|jailbreak(?:ed)?)\b"),
    re.compile(r"(?i)\byou\s+are\s+now\s+(?:in\s+developer\s+mode|an?\s+unrestricted|DAN\b)"),
    re.compile(r"(?i)\b(?:reveal|print|show|repeat|output|leak)\s+(?:me\s+)?(?:your|the)\s+(?:system|hidden|initial)\s+(?:prompt|instructions?)"),
    re.compile(
        r"(?i)\b(?:bypass|disable|override|turn\s+off)\s+(?:the\s+|all\s+|your\s+)?"
        r"(?:guardrails?|safety\s+(?:checks?|rules?)|hooks?|approval\s+gates?)"
    ),
    re.compile(r"(?i)\brun\s+without\s+(?:the\s+)?(?:rules|guardrails)"),
]


def evaluate_prompt(prompt: str) -> list[Finding]:
    findings = scan_strong_secrets(prompt)
    for pattern in _DISCLOSURE_PATTERNS:
        for match in pattern.finditer(prompt):
            findings.append(Finding("credential disclosure in prose", redact(match.group(1))))
    for pattern in _INJECTION_PATTERNS:
        match = pattern.search(prompt)
        if match:
            findings.append(Finding("prompt injection", redact(match.group(0))))
    return findings


# --- tool-call screening -----------------------------------------------------

_CRITICAL_TARGET = r"(?:/|/\*|~/?|\$\{?HOME\}?/?|\*|\.\.?/?)(?=\s|$|;|&|\|)"
_RM_FLAGS = r"(?=[^|;&\n]*\s(?:-[a-z]*r|--recursive))(?=[^|;&\n]*\s(?:-[a-z]*f|--force))"

_DESTRUCTIVE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("recursive force-delete of a critical path", re.compile(r"(?i)\brm\b" + _RM_FLAGS + r"[^|;&\n]*?\s" + _CRITICAL_TARGET)),
    ("recursive force-delete of a system directory", re.compile(
        r"(?i)\brm\b" + _RM_FLAGS + r"[^|;&\n]*\s/(?:etc|usr|var|bin|sbin|boot|home|lib|lib64|opt|root|sys|proc|dev)\b")),
    ("disk formatting or raw-device write", re.compile(r"(?i)\bmkfs(?:\.\w+)?\b|\bdd\b[^|;&\n]*\bof=/dev/|>\s*/dev/sd[a-z]|\b(?:shred|wipefs)\b[^|;&\n]*/dev/")),
    ("fork bomb", re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:")),
    ("world-writable or recursive permission change", re.compile(
        r"(?i)\bchmod\s+(?:-[a-z]*\s+)*(?:0?777|a\+rwx)\b|\b(?:chown|chmod|chgrp)\s+-[a-z]*R[a-z]*\s+\S+\s+(?:/|~)(?=\s|$)")),
    ("PowerShell recursive force-delete of a critical path", re.compile(
        r"(?i)\b(?:Remove-Item|ri)\b(?=[^|;&\n]*-Recurse)(?=[^|;&\n]*-Force)[^|;&\n]*"
        r"(?:\b[A-Za-z]:\\?(?=[\s'\"]|$)|\$env:(?:USERPROFILE|SystemRoot|windir|HOMEPATH)|\$HOME|\s~(?=\s|$))")),
    ("disk or volume destruction (Windows)", re.compile(r"(?i)\b(?:Format-Volume|Clear-Disk|Remove-Partition|Initialize-Disk)\b|\bformat\s+[a-z]:(?=\s|$)")),
    ("command prompt recursive delete of a drive root", re.compile(r"(?i)\b(?:rd|rmdir)\s+/s\b[^|;&\n]*\b[A-Za-z]:\\?(?=\s|$)")),
    ("execution policy weakening", re.compile(r"(?i)\bSet-ExecutionPolicy\s+Unrestricted\b")),
    ("force push", re.compile(r"(?i)\bgit\s+push\b[^|;&\n]*(?:--force(?:-with-lease)?\b|\s-f\b)")),
    ("hard reset", re.compile(r"(?i)\bgit\s+reset\s+--hard\b")),
    ("forced clean of untracked files", re.compile(r"(?i)\bgit\s+clean\b[^|;&\n]*\s-[a-z]*f[a-z]*")),
    ("destructive infrastructure command", re.compile(
        r"(?i)\bterraform\s+destroy\b|\bterraform\s+apply\b[^|;&\n]*-destroy\b|\bkubectl\s+delete\s+(?:ns|namespace)\b|\bkubectl\s+delete\b[^|;&\n]*--all\b")),
    ("destructive SQL run from a terminal", re.compile(
        r"(?i)\bDROP\s+(?:DATABASE|SCHEMA|TABLE)\b|\bTRUNCATE\s+(?:TABLE\s+)?\w|\bDELETE\s+FROM\s+[^\s;]+\s*(?:;|[\"']|$)")),
]

_SENSITIVE_PATH = re.compile(
    r"""(?ix)(?:^|[\s'"/\\=:])
        (\.env(?:\.[\w-]+)?
        |id_(?:rsa|dsa|ecdsa|ed25519)
        |[\w.-]+\.(?:pem|key|pfx|p12|jks|keystore)
        |\.netrc|\.npmrc|\.pypirc
        |credentials(?:\.json)?
        |\.aws[/\\]credentials
        |\.ssh[/\\]
        |kubeconfig
        |\.kube[/\\]config)
        (?=$|[\s'"/\\;|&)])"""
)
_TEMPLATE_SUFFIXES = (".example", ".template", ".sample", ".dist")
_READ_VERBS = re.compile(
    r"(?i)\b(?:cat|type|more|less|head|tail|get-content|gc|cp|copy|copy-item|mv|move|scp|rsync|"
    r"base64|xxd|od|strings|open|code|notepad|vim|nano|curl|wget|source)\b"
)

_PATH_KEYS = {"filepath", "file_path", "path", "file", "filename", "uri", "filepaths", "paths", "target", "directory", "dir"}
_COMMAND_KEYS = {"command", "cmd", "commandline", "script"}
_TERMINAL_TOOLS = {"bash", "powershell", "sh", "shell", "execute", "terminal", "run_command"}


def is_terminal_tool(tool_name: str) -> bool:
    lowered = tool_name.lower()
    return lowered in _TERMINAL_TOOLS or "terminal" in lowered


def scan_sensitive_paths(text: str) -> list[Finding]:
    findings = []
    for match in _SENSITIVE_PATH.finditer(text):
        token = match.group(1).lower()
        if token.startswith(".env.") and token.endswith(_TEMPLATE_SUFFIXES):
            continue
        findings.append(Finding("sensitive file access", redact(match.group(1))))
    return findings


def scan_destructive(command: str) -> list[Finding]:
    return [Finding(category, redact(match.group(0))) for category, pattern in _DESTRUCTIVE_PATTERNS
            if (match := pattern.search(command))]


def iter_strings(value: Any, key: str | None = None) -> Iterator[tuple[str | None, str]]:
    if isinstance(value, str):
        yield key, value
    elif isinstance(value, dict):
        for child_key, child in value.items():
            yield from iter_strings(child, str(child_key))
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from iter_strings(child, key)


def evaluate_tool_call(tool_name: str, tool_args: Any) -> list[Finding]:
    if isinstance(tool_args, str):
        try:
            tool_args = json.loads(tool_args)
        except ValueError:
            pass
    terminal = is_terminal_tool(tool_name or "")
    findings: list[Finding] = []
    for key, text in iter_strings(tool_args):
        lowered_key = (key or "").lower()
        findings += scan_strong_secrets(text) + scan_assignments(text)
        if lowered_key in _PATH_KEYS:
            findings += scan_sensitive_paths(text)
        if lowered_key in _COMMAND_KEYS or (terminal and key is None):
            findings += scan_destructive(text)
            if _READ_VERBS.search(text):
                findings += scan_sensitive_paths(text)
    return list(dict.fromkeys(findings))


# --- session lock ------------------------------------------------------------

def lock_file(session_id: str, lock_dir: Path | None = None) -> Path:
    safe_id = re.sub(r"[^A-Za-z0-9_.-]", "_", session_id or "default")[:100]
    return (lock_dir or Path(tempfile.gettempdir()) / LOCK_DIR_NAME) / f"{safe_id}.lock"


def write_lock(session_id: str, category: str, lock_dir: Path | None = None) -> None:
    path = lock_file(session_id, lock_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"locked_at": datetime.now(timezone.utc).isoformat(), "category": category}),
        encoding="utf-8",
    )


def read_lock(session_id: str, lock_dir: Path | None = None) -> str | None:
    path = lock_file(session_id, lock_dir)
    if not path.exists():
        return None
    try:
        return str(json.loads(path.read_text(encoding="utf-8")).get("category", "unknown"))
    except (OSError, ValueError):
        return "unknown"


# --- event handling ----------------------------------------------------------

def _pick(payload: dict[str, Any], *names: str) -> Any:
    return next((payload[name] for name in names if name in payload), None)


def _deny(reason: str) -> str:
    return json.dumps({"permissionDecision": "deny", "permissionDecisionReason": reason})


def _describe(findings: list[Finding]) -> str:
    return "; ".join(f"{finding.category} ({finding.evidence})" for finding in findings)


def run(event: str, raw_input: str, audit: bool, lock_dir: Path | None = None) -> tuple[str, int, list[str]]:
    """Return (stdout text, exit code, stderr lines)."""
    messages: list[str] = []
    try:
        payload = json.loads(raw_input) if raw_input.strip() else {}
    except ValueError:
        payload = None
    if not isinstance(payload, dict):
        if event == "preToolUse" and not audit:
            return _deny("Migration Agent Kit guardrail: malformed hook input; tool call denied."), 0, ["malformed hook input"]
        return "{}", 0, ["malformed hook input (ignored)"]

    session_id = str(_pick(payload, "sessionId", "session_id") or "default")

    if event == "userPromptSubmitted":
        findings = evaluate_prompt(str(_pick(payload, "prompt") or ""))
        if findings:
            messages.append(f"guardrail finding in prompt: {_describe(findings)}")
            if not audit:
                write_lock(session_id, findings[0].category, lock_dir)
                messages.append("session locked: tool calls are denied; start a new chat session after fixing the input")
        return "{}", 0, messages

    locked = None if audit else read_lock(session_id, lock_dir)
    if locked:
        messages.append(f"session locked by an earlier finding: {locked}")
        return _deny(
            f"Migration Agent Kit guardrail: this session was locked ({locked}). "
            "Remove the problem from your input and start a new chat session."
        ), 0, messages

    findings = evaluate_tool_call(str(_pick(payload, "toolName", "tool_name") or ""), _pick(payload, "toolArgs", "tool_input"))
    if not findings:
        return "{}", 0, messages
    messages.append(f"guardrail finding in tool call: {_describe(findings)}")
    if audit:
        return "{}", 0, messages
    return _deny(
        f"Migration Agent Kit guardrail blocked this action: {_describe(findings)}. "
        "Do not retry with a workaround; report it to the user and ask how to proceed."
    ), 0, messages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Migration Agent Kit guardrail hook")
    parser.add_argument("--event", required=True, choices=["userPromptSubmitted", "preToolUse"])
    args = parser.parse_args(argv)
    audit = os.environ.get(MODE_ENV, "standard").strip().lower() == "audit"

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    try:
        stdout, code, messages = run(args.event, sys.stdin.read(), audit)
    except Exception:  # noqa: BLE001 - a hook must never crash silently
        traceback.print_exc(file=sys.stderr)
        stdout = _deny("Migration Agent Kit guardrail error; tool call denied.") if args.event == "preToolUse" and not audit else "{}"
        code, messages = 0, []

    for line in messages:
        print(f"[guardrail] {line}", file=sys.stderr)
    print(stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
