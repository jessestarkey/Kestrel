# AI-8.15.2: Memory Write Authorization and Provenance Labeling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.15](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard, Platform Team lead |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

Every write to the coding agent's memory now passes the memory policy in OPA first. The policy allows a write only when a developer asked for it, or when the session's own developer approved a note the agent proposed. A write from content the agent processed is refused, and a policy that does not answer refuses the write too.

Each entry is labeled with its scope, origin, author, approval, delegation chain, session, write and confirmation times, trust level, and content digest. A developer's request is trusted as the developer, and an approved proposal as agent-proposed. The approval and delegation fields match the tool-call records, so every trust decision reads one schema.

The module seals each entry with HMAC-SHA256 over its label and text, using a Key Vault secret only the service's identity reads. On every recall it compares the seal in constant time, and refuses an entry whose text or label changed. The refusal is logged as a memory-recall record, and Splunk alerts the Security Team on it.

System instructions and instruction files stay outside memory. The policy refuses a write that targets them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The memory module](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.py) | Real, in this repository |
| [The memory policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/memory.rego) | Real, in this repository |
| [The memory register's origins, label, and integrity settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.yaml) | Real, in this repository |
| [The logging schema's memory records](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The memory detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/agent-memory.yaml) | Real, in this repository |
| [SIA-2026-0001, Section 5](https://github.com/jessestarkey/Kestrel/wiki/SIA-2026-0001-Coding-Agent-Memory) | Real, in this repository |
| The memory sealing secret in Key Vault | Notional, would exist in a live system |

## How It Was Verified

- [The memory module's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_memory.py) alters a stored entry's text and, separately, its trust label, and both are refused on recall with an integrity record.
- The same test shows a processed-content write refused as a blocked memory-write record, and an unreachable policy refusing the write.
- [The memory policy's tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/memory_test.rego) refuse a proposal approved by another developer, a proposal with no approval, and a write aimed at instructions.
- [The memory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check_memory.py) fails when the module seals a different set of fields from the label, or when the label holds a field the index lacks.
