# NE-1.6.3: Conduit Access Control and Allow-Listing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [NE-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Platform Team for Panorama |
| Approved by | The Configuration Control Board, under the CMP's rule base change process, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4 (partial), SC-7(5) (partial) |

## What Was Done

Every conduit permits only named applications between named zones, and everything else is denied. A new OpenTofu root, `infra/network/ground-segment`, builds one Panorama device group for every ground segment firewall from the zone model. It adds one rule per conduit rule, in the model's order, and a final rule denying everything else. Every rule logs at session end to the DMZ relays over TLS. The two conduits to the reserved workstation zone are built disabled.

The command, telemetry, and launch applications appear only on the conduits inside a site, never on a conduit to the DMZ. A rule that reaches the DMZ names the one component it reaches. In the shared rule base, three hub rules reach the DMZ components: recordings to the data lake, counter-signed packages to the staging servers, and maintenance sessions to the jump hosts. No rule base address falls inside an operating site.

The rules are validated on the spare station and the simulator in Phase 2. Each site's firewall takes them when the fleet integrates in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ground segment root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ground-segment/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ground-segment/tests/conduits.tftest.hcl) | Real, in this repository |
| [`rulebase.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), the DMZ component addresses and three hub rules | Real, in this repository |
| [`access-point.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/access-point.yaml), the management exception for the package transfer | Real, in this repository |
| [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| [The zone model check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_zones.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ot_zones.py) | Real, in this repository |
| Each site's firewall running the device group | Notional |

## How It Was Verified

- `tofu test` passes 4 runs against a mock provider, covering the rule order and final deny, the single DMZ component, the disabled reserved conduits, and the addresses.
- `tofu fmt -check` passes on the root.
- The rule base checks pass with 51 rules, and the access point, PPSM, and insecure protocol checks pass with the new rules.
- The custom App-IDs for command, telemetry, and launch traffic come from NE-2.11 and are a confirm item for a live system.
