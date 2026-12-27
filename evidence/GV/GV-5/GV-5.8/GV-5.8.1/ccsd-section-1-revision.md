# GV-5.8.1 Proposed CCSD Revision 1.2: Section 1 Interconnections

> **Notional system.** KESTREL is fictional. This record shows a proposed CCSD revision as it went to the AO, before approval.

| Field | Value |
|---|---|
| Proposed revision | CCSD version 1.2, Section 1 only |
| Drafted by | Jordan Ellery, PMO ISSE |
| Sent | 2030-03-27, on the demo clock, to the government AO for approval and to the SCA for review |
| Under | Condition C7 of [the decision on IATT-2028-EXT](../../GV-5.7/GV-5.7.4/decision-iatt-2028-ext.md), plan step 1, and item 5 of What the ATO Package Must Hold |
| Trigger | Two interconnections signed on 2027-12-30, after CCSD 1.1, under the CCSD's Periodic Review and Revision |
| Status | Approved by the government AO on 2030-05-06, in [the decision on IATT-2028-EXT2](../../GV-5.7/GV-5.7.4/decision-iatt-2028-ext2.md), unless the SCA objected by 2030-05-20. The records hold no objection. The PMO ISSE enters it in `docs/02-ccsd.md` by 2030-06-30, under condition C11's plan |

## Why the Revision Is Needed

The DNS threat feed vendor and the paging service were signed as interconnections on 2027-12-30, under KESTREL-ISA-2027-05 and KESTREL-SVC-2027-01. Both run over flow F29. The categorization reassessments of 2028-07-17 and 2029-06-27 each found that Section 1 still lists ten interconnections and names neither one. Each proposed this revision, and neither found that the omission moves a level.

## The Proposed Change

The sentence that opens the interconnection list changes from "ten interconnections" to "twelve interconnections". Two bullets follow the Microsoft 365 DoD tenant:

- **The DNS threat feed vendor** delivers lists of malicious domains to the DNS resolvers on both sides by scheduled transfer.
- **The paging service** carries on-call pages out of the boundary, each holding only an incident ID and a severity.

## What the Revision Does Not Change

The revision adds no information type, and neither interconnection carries a value above the system's. Section 4's levels stay High for confidentiality and integrity and Moderate for availability. No control selection changes, so the SADD needs no revision against it.

The categorization check recomputes the levels from the CCSD and fails on any revision until the categorization is reassessed. Once the AO approves, the PMO ISSE enters the revision in `docs/02-ccsd.md` with a reassessment dated the same day. Until then, the package carries CCSD 1.1 with this record beside it, and the attestation lists the pending approval as known gap GAP-2030-02.
