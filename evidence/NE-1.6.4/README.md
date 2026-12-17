# NE-1.6.4: IT/OT Demilitarized Zone

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [NE-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | The Platform Team, with Fleet Operations |
| Approved by | The Configuration Control Board, for the CMP's Section 8, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7 (partial), SC-7(5) (partial) |

## What Was Done

The IT/OT DMZ now holds four kinds of component, each with its own address range inside the DMZ segment. Staging servers take recordings from the stations and write them to the data lake over F3, and hold counter-signed packages for the stations to collect over F6. Relays carry the sites' logs, time, and revocation lists over F22. Jump hosts end each maintenance session from the privileged access platform and open a second session to the station. The ground segment Panorama manages the site firewalls, so firewall management never crosses from IT into OT.

Each site reaches the DMZ through an encrypted tunnel over DISN, F33, which routes only the DMZ's range. F33 stays pending in the PPSM baseline, needed by 2028-12-31, since it is registered with each site's DISN transport. The silent segment detection now expects traffic from the DMZ, and a new source class records the ground segment firewalls, waiting until each site's firewall reports in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| [`rulebase.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), the four DMZ component addresses | Real, in this repository |
| [`ppsm.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml), the pending F33 entry | Real, in this repository |
| [`network.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/network.yaml), the DMZ expecting traffic and the operating sites kind | Real, in this repository |
| [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), the ground segment firewalls source | Real, in this repository |
| The DMZ hosts as built, and each site's DISN tunnel | Notional |

## How It Was Verified

- The zone model check confirms each component sits inside the DMZ segment, appears in the rule base at the same range, and overlaps no other.
- It also confirms the tunnel routes only the DMZ range and F33 is registered or pending.
- `infra/splunk/check.py`, `render.py --check`, and the Splunk test pass with the DMZ expecting traffic.
