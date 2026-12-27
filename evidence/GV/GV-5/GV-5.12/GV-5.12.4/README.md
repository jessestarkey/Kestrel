# GV-5.12.4: Reciprocity and Joint Authorization Terms

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [GV-5.12](https://github.com/jessestarkey/Kestrel/issues/1497) |
| Issue | [#1501](https://github.com/jessestarkey/Kestrel/issues/1501) |
| Performed by | Security Team (ISSM) Marcus Oyelaran, with the PMO ISSE Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6(2) (partial) |

## What Was Done

The provider register now records the terms on which the government AO accepts each other authority's decision, and how a change on either side reaches the other.

- **Reciprocity.** Six entries cover the authorizations KESTREL inherits: the two cloud provisional authorizations, the DISA connection, DoD PKI, the CSSP's certification, and the alternate site. Each names its instrument, what KESTREL accepts, and what the other authority accepts in return.
- **Joint terms.** Two entries cover authorities that decide alongside the government AO. One is the IL6 enclave's AO for the cross-domain path. The other is the airworthiness authority for the aircraft KESTREL commands. Each names the overlays and conditions on both sides and a notice period of 30 days.
- **Change paths.** Every entry states how a change approved by one authority reaches the other, in both directions.
- **Out of scope.** KESTREL holds neither SCI nor SAP data, so no joint SCI and SAP terms apply. Partner nation terms follow with the Phase 3 memoranda of agreement.

The generated Provider Authorization Register now shows the terms in their own table.

## Artifacts

| Artifact | Kind |
|---|---|
| [The provider register's reciprocity terms](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/wiki.py) | Real, in this repository |
| [Provider Authorization Register](https://github.com/jessestarkey/Kestrel/wiki/Provider-Authorization-Register) | Real, in this repository |
| The signed terms from each authority | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every provider the register cites has terms, and every interconnection whose other party has an AO has joint terms citing its agreement number. It confirms joint terms give notice and a path back to the other authority.
- Its test proves seventeen broken registers are rejected, seven of them for these terms, and the page generator's check confirms the page matches the register.
