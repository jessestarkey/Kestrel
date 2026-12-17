# Delivery: Azure Virtual Desktop session hosts on Azure Dedicated Host

> **Notional.** KESTREL is fictional. This record stands in for a provider's answer that a live program would file. No support case number or document number is real.

| Field | Value |
|---|---|
| Party | The IL5 cloud provider, Azure Government support |
| Delivered | A written confirmation that Azure Virtual Desktop session hosts may run on Azure Dedicated Host in both US Gov regions (notional) |
| Delivery date | DATE-PENDING |
| Received by | Platform Team, with the ISSM, Marcus Oyelaran |
| Unblocks | NE-2.7.4, and the provider register's item `avd-dedicated-hosts` |

## What Was Delivered

Microsoft's IL5 guidance requires dedicated hosts for every virtual machine in the US Gov regions, but no Azure Virtual Desktop page says whether a session host may run on one. The Platform Team had chased the question three times. Azure Government support answered in writing that a session host is an ordinary virtual machine registered to a host pool, so it may be placed on a dedicated host like any other. It added that the portal's host pool wizard cannot place one there, so the hosts must be built by code and then registered.

The answer also confirmed two related points. Private Link for Azure Virtual Desktop is offered in both US Gov regions, with the connection, feed, and global sub-resources. A host pool may refuse public network access for both clients and session hosts once every endpoint is in place.

## What It Allows KESTREL to Build

- The VDI root's session hosts on the VDI spoke's dedicated hosts, built by OpenTofu and registered to their pools by the desktop agent (NE-2.7.4).
- The host pools and the workspace with public network access disabled, reached only through their private endpoints (NE-2.7.1).

## Limits and Open Terms

- Start VM on Connect and the portal's autoscale plans were not confirmed for dedicated hosts, so the pools keep their hosts running and are sized by hand.
- The VDI spoke has two DSv5-Type1 hosts, which hold the Phase 1 sizing of eight session hosts. A larger pool needs more hosts and the quota for them.
