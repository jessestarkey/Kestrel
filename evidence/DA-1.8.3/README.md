# DA-1.8.3: Media Sanitization and Destruction Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DA-1.8](https://github.com/jessestarkey/Kestrel/issues/993) |
| Issue | [#996](https://github.com/jessestarkey/Kestrel/issues/996) |
| Performed by | Fleet Operations, with IT Operations for drive sanitization |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MP-6 (partial), MP-6(1) (partial), MP-6(2) (partial), SI-12(3) (partial) |

## What Was Done

The Media Protection Procedures promised sanitization from Phase 2 but set no method by media type. A new Section 3 now does, from a sanitization block in the media register that a check holds to three rules. First, media leaving KESTREL's control ends in a purge or destruction. Second, flash media is destroyed before it leaves, since a purge of flash cannot be confirmed sector by sector, and KESTREL destroys its hard drives too so one rule covers every drive. Third, anything that held CCSD row 13 key material is zeroized and then destroyed.

Seven media types are covered: hard drives, solid state drives, station disks, mission storage modules, key loaders, HSMs, and datalink crypto modules. Each names its method before reuse, its method before it leaves, and who performs it. Government media goes back to its sender or is destroyed as the sender directs, and cloud media is inherited from the provider.

A second person verifies every action, by the erasure tool's read-back, the module's zeroized state, or watching the shredder and checking the particle size. The performer and verifier both sign a certificate carrying the fields NIST SP 800-88 Rev. 2 lists. The erasure stations and shredders are tested each year against a seeded drive and a measured sample (MP-6(2)).

Building the section found three places that disagreed with it. The DMP's purge method said media could leave after a purge, so it now says purge is for reuse and media leaving is destroyed. CMP Section 3's decommissioning table said drives were wiped before a server left, and CMP Section 14 let repaired components leave after a Blancco purge. Both now follow Section 3.

Items to confirm on a live system:
- The rated particle size of each site's shredder for solid state media, and the first equipment test.
- That Blancco Drive Eraser's verification pass reads back every addressable sector on the drive models KESTREL runs.

## Artifacts

| Artifact | Kind |
|---|---|
| [`tools/media/media.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/media.yaml), its sanitization block, with [the check](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/check.py), its test, and the [page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/wiki.py) | Real, in this repository |
| [Media Protection Procedures, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Media-Protection-Procedures#3-sanitization-and-destruction) | Real, in this repository |
| The DMP's purge and destruction methods, and CMP Sections 3 and 14 | Real, in this repository |
| Signed certificates of sanitization and destruction, and equipment test records | Notional |

## How It Was Verified

- The media check passes, and its generator confirms the page's sanitization table matches the register.
- Its test now rejects 19 broken copies, 11 of them for sanitization. These include flash media purged and released, an HSM destroyed without zeroizing, a method the DMP lacks, a record one person signs, and equipment tested every two years.
