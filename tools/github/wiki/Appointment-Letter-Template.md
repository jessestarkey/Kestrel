> **Notional system.** KESTREL is fictional. This page stands in for the appointment letter template in KESTREL's self-hosted Confluence. Its names and decisions are invented to show a completed template.

# KESTREL Appointment Letter Template

This template is the form every ISSM and ISSO appointment letter takes. The program manager signs the ISSM's letter, and the ISSM signs each ISSO's, under the Governance Program Charter's Section 2. A letter is not in force until the appointee has signed it, since an unsigned letter records intent rather than acceptance.

**NIST Control Mapping:** PM-2 (partial), held through GV-1.3.

**How it is kept.** Each letter's details are recorded in the [appointment register](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/register.yaml), and its signed copy is filed with the GV-1.3.2 evidence. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/check.py) in the Validate infrastructure workflow holds every letter to this template and to the charter. The charter's register table is [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/build.py) from the same file.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Template Version | 1.0 |
| Date | 2027-12-03 |
| Prepared By | KESTREL ISSM |
| Approved By | The program manager, as owner of Section 2 of the Governance Program Charter |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2027-12-03 | KESTREL ISSM | Initial template, approved by the program manager |

---

## 1. The Letter

*Traces to GV-1.3.1.*

> **MEMORANDUM FOR** *the appointee's name*, *the appointee's organization*
>
> **SUBJECT:** Appointment as *the role* for KESTREL
>
> 1. **Appointment.** You are appointed as *the role*, the person named above, effective *the effective date*.
> 2. **Boundary.** This appointment covers *the part of the KESTREL authorization boundary*, as the System Description sets it.
> 3. **Authority.** This appointment confers authority for *the duties and decisions it covers*. You hold no authority beyond what this letter and the Governance Program Charter grant.
> 4. **Responsibilities.** You accept *the responsibilities of the role*, as Section 2 of the Governance Program Charter sets them, and you keep the qualification it requires.
> 5. **Duration.** This appointment remains in force until it is reissued or terminated. It is reissued within 10 business days of a change to your position, the boundary, or the authority, and it ends on your last day in the role.
>
> *The appointing official's signature*, *name*, *title*, *date*
>
> **ACKNOWLEDGMENT.** I accept this appointment and its responsibilities.
>
> *The appointee's signature*, *name*, *date*

---

## 2. Issuing and Tracking a Letter

*Traces to GV-1.3.2.*

**Issuing.** The appointing official fills each field, signs, and sends the letter to the appointee, who signs the acknowledgment. The letter takes effect on its stated date, never before the appointee signs.

**Tracking.** The ISSM records the letter in the register and files its signed copy. The register governs on who holds a role, and the ISSM reconciles it against the charter's roles table and the SSP's responsibility matrix in each annual review.

---

## 3. Personnel Changes

*Traces to GV-1.3.3.*

**What triggers a change.** A change to a holder's position, the boundary, or the authority, and every departure. Until Deprovisioning-on-Termination Automation (`ID-1.8.2`) carries the personnel trigger, the program manager's office opens a Jira issue to the ISSM for each change, the same day it is known.

**Reissuing.** The appointing official issues a new letter within 10 business days. The register marks the old letter superseded, with the change, its date, and the new letter.

**Departing.** A departing holder's letter is terminated on their last day, and the register is updated the same day. If the role would sit vacant, the appointing official issues an interim letter, so no duty is left unassigned.

---

## Approval

**Approved By:** The program manager, Dana Whitfield, as owner of Section 2 of the Governance Program Charter. Recorded in decision [CCB-2027-053](Configuration-Control-Board-Decision-Log).

**Approval Date:** 2027-12-03.

---

## Periodic Review and Revision

**Review Cadence:** Each year, with the charter's roles and responsibilities review.

**Revision Triggers:**
- A change to the charter's roles or to who appoints them
- A change to DoDM 8140.03 qualification requirements
- An assessment finding about appointment letters
