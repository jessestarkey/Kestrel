# NE-3.2.2: On-Premises IDPS Sensor Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(1) (partial) |

## What Was Done

The four licensed Corelight sensors now have a register that places each one and says why. Each watches where the hub firewalls do not:

1. **dc-sensor-01**, on a passive tap of the data center hub pair's fabric-facing links, where every flow between the fabric and the circuits crosses.
2. **dc-sensor-02**, on an ACI SPAN session of the five mission endpoint groups, which the fabric joins inside one leaf pair without the hub.
3. **dc-sensor-03**, on a tap of the IT/OT DMZ, between the hub and the hosts that broker the operating sites.
4. **alt-sensor-01**, on a SPAN session of the alternate site firewall pair's inside ports.

No sensor sits inline. Each entry records why, since an inline failure on any of these links would cut mission traffic, and the check requires an inline sensor to fail open. Every data center and alternate site segment is watched, except the two out-of-band networks, which the register lists with the reason. Each sensor's records reach Splunk as the network-sensors source, and the network telemetry register now lists that source at the alternate site as well. The sensors and the hubs' engines therefore feed one correlated view.

The SPAN sessions are fabric access policies, which the aci root does not manage, so they are set at build under a change record like the L3Out.

Items to confirm on a live system:
- The ACI SPAN session and the alternate site's switch SPAN session deliver both directions to each sensor, owned by the Platform Team, by 2028-11-30.
- Each sensor appears in the Corelight fleet manager and sends records to Splunk, owned by the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/sensors.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_sensors.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_sensors.py) | Real, in this repository |
| [The network telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/network.yaml), with the alternate site's sensor | Real, in this repository |
| [CMP, Section 11, Traffic Inspection Tuning](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| The SPAN sessions and the sensors' records | Notional, would exist in a live system |

## How It Was Verified

- The sensor check confirms every on-premises segment is watched or unwatched with a reason, every sensor sits at its own site and out of band, the sensors fit contract C14, and their source is configured and listed at each site.
- Its test proves eleven broken registers are rejected, among them an inline sensor that fails closed and more sensors than the license.
- The Splunk check confirms the network telemetry register still maps every place to its sources.
