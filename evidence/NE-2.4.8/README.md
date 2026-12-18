# NE-2.4.8: TLS Inspection Advanced Filtering

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(10) (partial), AC-4(4) (partial), SI-4(10) (partial) |

## What Was Done

Both hub pairs now decrypt outbound TLS as a forward proxy, so Threat Prevention, URL filtering, and the data filtering profiles see the content of what leaves. The rule base's new decryption section drives it, and the Panorama root builds a decryption profile and a decryption policy from it in the shared device group.

Each hub pair re-signs outside certificates with its own forward trust authority. Both are intermediates under KESTREL's root, so every KESTREL host already trusts them. Each pair generates its key and sends only a request to the root's key ceremony. The two authorities are in the PKI register, with expiry alerts and the authority compromise revocation case, and the cryptographic inventory records the inspection with its mitigation.

The profile refuses any server KESTREL could not trust directly. That covers an expired, untrusted, unknown, or timed-out certificate, a name mismatch, a server asking for a client certificate, and any version or suite below the KMP's TLS baseline.

Six outbound rules are decrypted. Three stay encrypted, each with a reason of a class the check accepts. Microsoft asks that Microsoft 365 domains bypass decryption. The CSSP's telemetry receiver and the cross domain solution authenticate KESTREL by certificate, which a forward proxy cannot pass on. A first rule exempts mutual TLS between workload identities inside KESTREL.

Building the exemptions turned up a gap in the rule base. The indexers forward to the CSSP on Splunk's port 9997, while the CSSP rule allowed only the application's default, 443. A new rule now carries the telemetry on the named service, with its own PPSM entry and its own place in the CSSP's interconnection agreement record.

Items to confirm on a live system:
- The Panorama root plans and applies the decryption policy, with action values `decrypt` and `no-decrypt`, against Panorama, owned by the Platform Team, by 2028-10-31.
- Each hub pair generates its forward trust key and request, the root signs it with a path length of zero at a key ceremony, and the pair re-signs outside servers that present ECDSA certificates, owned by the Platform Team (Tier 0 administrators), by 2028-11-30.
- The CSSP's receiver requires each indexer's certificate, which is the reason the telemetry rule is exempt, owned by the Security Team, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rule base's decryption section](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_decryption.py), and [the test of broken versions](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_decryption.py) | Real, in this repository |
| [The `panorama` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/panorama) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [The PKI register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml) and [the cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation), and [KMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#4-certificate-management) | Real, in this repository |
| The forward trust certificates, the key ceremony record, and the hubs' decryption logs | Notional, would exist in a live system |

## How It Was Verified

- The decryption check passes, and its test rejects fourteen broken versions, including an outbound rule neither decrypted nor exempt, an exemption without a reason class, TLS 1.0, and the two hubs sharing one authority.
- The Panorama root's tests confirm the workload exemption comes first, only listed rules decrypt and only toward the outside, and every rule logs its handshakes.
- The PKI, lifecycle, PPSM, rule base, and interconnection checks pass with the new authorities, the telemetry rule, and its entry.
- Microsoft's guidance to bypass decryption for Microsoft 365 domains was confirmed in its Microsoft 365 network connectivity principles. Palo Alto's decryption documentation confirms a forward proxy cannot decrypt sessions with client authentication, and the provider's documentation gave the profile and policy attributes.
