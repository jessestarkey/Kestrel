# DE-2.4.8: Agentic AI Tool-Call and Action Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1156](https://github.com/jessestarkey/Kestrel/issues/1156) |
| Performed by | Ruth Castellanos, chief engineer, with Jordan Ellery, PMO ISSE |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

The application log schema now defines an agent class. Each record of a tool call carries the tool, its parameters, the plan step, the approval behind it, and the chain of principals it acts for. It also carries the policy's decision and reason, and whether the call was dispatched, blocked, or escalated. A dispatched call adds the tool's result, reduced to its status and object identifiers. The session's end is recorded with its reason, and every record of one run shares a trace ID.

The shared logging library gained an agent method and refuses a tool-call record missing any of these fields in development and test. The coverage register now lists the agent class for the coding agent and the mission-planning agent, the two applications whose use cases can act, and names where each writes its records. It also lists the AI gateway beside the partner gateway.

The records ride the existing application source, and the AI gateway's records ride the edge source, so Splunk needs no new source and its volume stays at 480 GB.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application log schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The shared logging library](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/kestrel_log.py) | Real, in this repository |
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| [The coding agent's security analyzer, which writes its records](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/analyzer.py) | Real, in this repository |
| [ASP Section 3, Agent tool-call records](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |

## How It Was Verified

- [The logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/check.py) fails when the agent class lacks a field the design names, or when an application whose use case can act writes no agent records. It also fails when either API Management gateway is unlisted or its policy does not trace the caller. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/test_check.py) exercises the library and refuses each broken copy.
