# RS-1.1.2: Cloud-Native Threat Protection Platform Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

Defender for Cloud's findings are now bound into KESTREL's response path, so responders work from the Jira Service Management incident record rather than from each subscription's portal. The binding has three parts.

First, the findings. They already reach Splunk through the platform alerts source, and every Defender plan the landing zone enables is bound. A check reads the hub's and the spokes' `defender.tf` and fails if a plan is enabled that the binding does not cover, so a plan turned on later cannot raise findings nobody responds to.

Second, the record. A finding that opens or joins an incident copies its alert name, alert type, resource ID, subscription, provider severity, and tactics onto the incident record. The provider's severity is one input to the IRP's severity, never the result. The alert type selects the cloud runbook.

Third, state. The incident record is the master. Declaring the incident sets the finding in progress, closing it resolves the finding, and a false positive dismisses it. A finding the provider closes first leaves the incident open. Microsoft documents both the `az security alert update --status` command and the REST operation that resolves a subscription-level alert, and the support matrix lists continuous export and workflow automation as generally available in Azure Government.

The response actions the runbooks invoke are recorded with how each runs. A Splunk SOAR action must name the row of IRP Section 5 it runs under, word for word, so no playbook can take an action the IRP does not list. A manual action names its group in the identity baseline. Splunk SOAR itself is deployed under RS-3.1, and the enrichment and state playbooks are written against this binding when it is.

## Artifacts

| Artifact | Kind |
|---|---|
| [The threat protection binding and action catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/threat-protection.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check.py) and its test | Real, in this repository |
| [The Defender plans in the hub](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/defender.tf) and [each spoke](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) | Real, in this repository |
| [The Threat Protection Binding and Response Actions on the runbooks page](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Runbooks#threat-protection-binding) | Real, in this repository |
| The Splunk SOAR enrichment and state playbooks | Notional, written when SOAR is deployed under RS-3.1 |

## How It Was Verified

- The response check confirms the source exists in Splunk's source register, every enabled Defender plan is bound, the record carries the alert and resource IDs, and every SOAR action names an IRP Section 5 row.
- Its test rejects an unbound plan, a missing alert ID, a missing rule for a finding the provider closes first, a SOAR action under no IRP row, and a manual action by an unknown group.
