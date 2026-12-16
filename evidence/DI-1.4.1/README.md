# DI-1.4.1: Security Organization Permissions

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | Platform Team, with the Security Team |
| Approved by | CCB-PENDING |
| Controls supported | AC-6(1) (partial) |

## What Was Done

The Security Team's access to the inventory is now defined as code. Its group holds only the view role on the inventory's Assets schema. Discovery's integration accounts write records, and the Platform Team manages the schema. The CSSP gets no direct access and sees asset context only through the enrichment on each alert.

For each discovery and tagging source, the file names the read role the Security Team's group already holds in the role catalog: Azure Reader for Resource Graph and tag compliance, Security Reader for Defender for Endpoint's device inventory, and the Splunk user role for the lookup. A check fails if a Security Team or CSSP group holds a role that changes the inventory, if a member is neither a catalog group nor a discovery account, or if the group holds any administrative role.

Item to confirm on a live system: the Assets object schema role names and their rights.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inventory access file](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/access.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_access.py) and its test | Real, in this repository |
| The object schema role assignments in Assets | Notional, would exist in a live system |

## How It Was Verified

The access check passes against the role catalog, and its test rejects seven broken access files.
