# DA-1.2.4: Classification-to-Attribute Mapping and Policy Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DA-1.2](https://github.com/jessestarkey/Kestrel/issues/965) |
| Issue | [#969](https://github.com/jessestarkey/Kestrel/issues/969) |
| Performed by | Data Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the outcome's claims rest on Attribute and Policy Schema Definition and the enforcement activities |

## What Was Done

Each classification label now maps to one resource attribute, and the data access policy is written and tested against that mapping. The schema's copy in [`infra/policy/abac/schema`](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/abac/schema) lists which label each attribute reads, so the policy decides on the value the record is marked with.

The [data access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_access.rego) allows a request only when no rule denies it and a grant admits it. The deny rules turn each marking into a rule no grant can override.

- NOFORN reaches only United States citizens, and FEDCON only government staff and the performer.
- REL TO reaches United States citizens and the partner nations it names, and only REL TO information may be released.
- A record under a payload vendor's terms reaches only a subject holding that vendor's rights.
- A record without verified provenance never trains a model, leaves KESTREL, or reaches a partner.
- A missing label, an unknown value, or an unknown action is refused.

The [fixed access cases](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_access_test.rego) write 20 deny cases before 7 allow cases. Each dissemination control, each payload vendor, and unverified provenance has at least one deny case, so a policy that grants everyone access fails the suite. They run in OPA 1.4.2 on every change to the policy, the schema, or the label set. Testing against the deployed decision service waits for Policy Decision Point/Policy Engine Deployment in Phase 2, and DMP Section 1 says the cases run there before a bundle is promoted.

## Artifacts

| Artifact | Kind |
|---|---|
| [The data access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_access.rego) and [its access cases](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_access_test.rego) | Real, in this repository |
| [The label set](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/labels.yaml) and [the policy's copy of the schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/schema/data.json) | Real, in this repository |
| [The attribute check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_attributes.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_attributes.py) | Real, in this repository |
| [DMP, Section 1, Data Classification and Access Attributes](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#1-data-classification-and-access-attributes) | Real, in this repository |
| Test runs against the deployed decision service | Notional, from Phase 2 |

## How It Was Verified

- OPA 1.4.2 passes all 27 access cases, and `opa fmt` reports no difference.
- The attribute check confirms every deny case comes before the first allow case, and that each dissemination control, each vendor, and unverified provenance has a deny case. Its test proves a suite missing the NOFORN case or the second vendor's case is rejected.
- The check confirms every resource attribute reads a label in the label set, and every label is read by an attribute.
