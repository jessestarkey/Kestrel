> **Notional system.** KESTREL is fictional. This page stands in for the media protection procedures in KESTREL's self-hosted Confluence. Its names, identifiers, and decisions are invented to show completed procedures.

# KESTREL Media Protection Procedures

These procedures set which removable media KESTREL permits, how each kind is marked, and who may hold, move, and store it. Removable media is prohibited except for the three classes below. The procedures carry out the Media Protection design in the [Data](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/07-data.md) section of the SADD, and the [Data Management Plan](Data-Management-Plan) (DMP) names the disposition method each record class uses.

**NIST Control Mapping:** MP-1 (partial), MP-2 (partial), MP-3 (partial), MP-4 (partial), MP-5 (partial), MP-5(3) (partial), and MP-7 (partial), held through DA-1.8. The program manager issues the media protection policy, and these procedures carry it out.

**How it is kept.** The permitted classes are kept in [`tools/media/media.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/media.yaml), and the tables below are [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/wiki.py) from it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/check.py) in the Validate infrastructure workflow holds the file to the system description, to the CMP's device control rule, and to the DMP's disposition methods.

> **Phasing.** Government media arrives in late Phase 1, so its class applies from then. The mission storage modules and key loaders are proven on the spare aircraft in Phase 2 and apply across the fleet in Phase 3. Sanitization and destruction of media leaving service follow in Phase 2, with the decommissioning procedures.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Procedure Version | 1.0 |
| Date | DATE-PENDING |
| Prepared By | Fleet Operations, with the Data Team for government media and IT Operations for drives leaving service |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.0 |
| Classification / Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | DATE-PENDING | Fleet Operations | Initial procedures, approved by the Configuration Control Board in decision CCB-PENDING. Sets the three permitted classes, their marking, and their handling and transport (DA-1.8.1 and DA-1.8.2) |

---

## Purpose and Scope

These procedures cover every removable medium that may hold KESTREL data, at the data center, the alternate site, the IT/OT DMZ, and each operating site. They also cover media fixed inside equipment from the moment it is removed. They do not cover cloud storage media, which the provider sanitizes under its IL5 provisional authorization.

KESTREL's boundary holds CUI and no classified information. The IL6 enclave is reached only through the cross domain solution, never by media, so no class here carries a classified marking. Media for the enclave follows the enclave's own procedures.

The technical half of the prohibition belongs to Execution and Device Control (`DI-5.1`). Endpoint policy blocks removable storage on every IT host, and the media intake station is the one exception, as CMP Section 7 sets. These procedures are the procedural half, and the two name the same exception.

---

## 1. Marking

*Traces to DA-1.8.1.*

**What a marking carries.** Every permitted medium carries a permanent label with three things. These are the CUI marking, the handling caveat its contents need, such as the payload vendor whose terms apply, and the identifier its accountability record uses. The DoD CUI marking guidance under DoDI 5200.48 sets the label's form. Fleet Operations applies the label when a module or loader is issued, and the Data Team applies the intake label when government media arrives.

<!-- media-marking:start -->
| Class | Holds | Marking | Identifier | Protection | From |
|---|---|---|---|---|---|
| Aircraft mission storage modules | Raw sensor recordings and flight logs (CCSD rows 1 and 6) | A permanent label reading CUI, with the payload vendor whose terms apply (Vendor A or Vendor B) and the module's identifier | `MSM-<aircraft tail>-<slot>` | AES-256 under keys held in the aircraft's crypto module, so a module is readable only by a station or IT/OT DMZ reader holding the fleet key | Phase 2, on the spare aircraft, then across the fleet in Phase 3 |
| Encrypted government media | Government-furnished prior collection (CCSD row 7, over F28) | The sender's CUI marking, kept as received, plus a KESTREL intake label with the media's identifier | `GM-<year>-<number>` | The sender's encryption. KESTREL reads it only at the intake station and never writes to it | Phase 1, before prior collection arrives |
| Datalink key loaders | Datalink key material in transit to the crypto modules (CCSD row 13) | A permanent label reading CUI, KEY MATERIAL, TWO-PERSON CONTROL, with the loader's identifier | `KL-<number>` | Keys are wrapped by the HSM before loading and unwrapped only inside the FIPS 140-3 validated datalink module | Phase 2, on the spare aircraft, then across the fleet in Phase 3 |
<!-- media-marking:end -->

**No controlled-area exemption for removable media.** A removable medium is marked even while it stays inside a controlled area, such as a ground control station's operating area. An unmarked medium inside the area would leave it unmarked, so the exemption MP-3 allows is not taken for these classes.

**Media fixed inside equipment.** A server's drives, a station's internal disk, or an HSM is exempt from a media label while it is installed inside a controlled area. Its asset label and its record in Jira Service Management Assets identify it. The exemption ends when it is removed. Before it leaves the rack or station, it is labeled CUI, AWAITING SANITIZATION with its Assets key and the date removed, and bagged.

**New media types.** A medium the security classification guide does not list is marked the same way, as CUI with its caveat and identifier. Adding any new class of removable media is a revision to these procedures, and the Security Team must approve it first.

---

## 2. Handling, Transport, and Storage

*Traces to DA-1.8.2.*

**Who may use media.** Only media KESTREL has issued and registered, or government media received at the intake station, may be used. Each class names its issuer, its custodian, the record that accounts for it, and the only components that may read it.

<!-- media-handling:start -->
| Class | Issued by | Custodian | Accountability record | Transport | Storage | Read only at |
|---|---|---|---|---|---|---|
| Aircraft mission storage modules | Fleet Operations | A named custodian on the operating site's flight line roster | The module custody log in Jira Service Management Assets, updated when the module leaves an aircraft and at each handoff | In a sealed, tamper-evident container carried by the named custodian, who keeps it in sight from aircraft to station | The ground control station's locked media store between missions | Ground control stations, IT/OT DMZ |
| Encrypted government media | The government source. KESTREL issues none of this media | The Data Team member on duty at the intake station | The media intake log, from receipt through scanning to return or destruction | Received by hand or registered courier into the data center's controlled area, and kept there | The intake station's locked cabinet until returned to the sender or destroyed as the sender directs | Media intake station |
| Datalink key loaders | The ISSM, through the KMP's key custodians | Two named key custodians, neither alone | The key loader custody log, with both custodians' signatures for every checkout, load, and return | In a locked container that needs both custodians to open, carried with both present | The key custodians' safe, which needs both custodians to open | Ground control stations, Aircraft |
<!-- media-handling:end -->

**The accountability record.** Every movement of a medium is recorded before it happens. The record names the medium's identifier, the custodian handing it over, the custodian receiving it, the time, and the place. A key loader's record carries both key custodians' signatures for every checkout, load, and return. Each issuing team reconciles its records against the media on hand every quarter.

**Transport outside a controlled area.** A medium leaves its controlled area only in its class's container, carried by its named custodian, who keeps it in sight. Encryption protects its contents in transit, and the custodian protects the medium itself. The mission storage modules are readable only by a reader that holds the fleet key, at a station or the IT/OT DMZ, so a lost module exposes ciphertext only.

**Media bridging into the OT zone.** The mission storage modules and key loaders are the only media that cross into the ground segment, and both are read only by OT components. No medium carries data from the IT network into the OT zone. Certified models and flight plans reach the stations over F6 and F34 instead.

**Media leaving service.** A drive, module, or loader that fails or retires stays under these rules until it is sanitized. It is held in the site's locked media store, and its Assets record shows it awaiting sanitization. From Phase 2, Media Sanitization and Destruction Procedures (`DA-1.8.3`) and Secure Decommissioning Procedures (`DI-2.3`) purge, destroy, or zeroize it, using the methods the DMP names and NIST SP 800-88 Rev. 2. Each action is verified and recorded on a certificate of sanitization or destruction, which Rev. 2 lists the contents of.

**A lost or unaccounted medium.** The custodian reports it to the Security Team at once, and the Security Team handles it as an incident under the IRP. A key loader that is lost also starts the KMP's compromise procedure for every key it held.

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, approved version 1.0 in [CCB-PENDING](Configuration-Control-Board-Decision-Log), after the Security Team's review against the SADD and the ISSM's review of the key loader rules (Notional).

**Circulated To:** Fleet Operations, the Data Team, IT Operations, the Platform Team, the Security Team, the key custodians, and the PSO.

**Approval Date:** DATE-PENDING.

**Stored In:** KESTREL's Confluence, in the governance space, which only KESTREL's staff can read. The page's version history is the record of each revision.

**Modification Rights:** Only Fleet Operations edits the page, with the Data Team for government media. A revision takes effect once the Configuration Control Board approves it and its version history row is added.

---

## Periodic Review and Revision

**Review Cadence:** Annually, starting one year after version 1.0's approval. The marking rules are checked against the security classification guide each time.

**Revision Triggers:**
- A new class of removable media, or a new component that reads one
- A change to the security classification guide or the CUI marking guidance
- A lost or unaccounted medium
- A change to the device control rule in CMP Section 7
- A product substitution recorded in the Security Implementation Plan, for any product this document names
