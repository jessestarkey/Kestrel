# Delivery: PSO direction on spill sanitization methods

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the PSO would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO, who directs the sanitization of classified content |
| Delivered | The PSO's standing direction on sanitizing classified content found on KESTREL's media, by media type (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM) |
| Unblocks | RS-3.5.3 |

## What Was Delivered

The PSO reviewed the methods the spillage register proposes for each kind of media and gave a standing direction for each. First, flash-backed media, such as aircraft storage modules and workstation drives, is destroyed through the PSO's approved destruction channel. Second, cloud copies may be cryptographically erased, provided clean content moves to a new key first and the old key is purged with no copy left. Third, disk copies in the data center are deleted with every version and then purged, unless the classification of the spilled content calls for destruction. The PSO keeps the right to direct a stricter method for any single spill.

## What It Allows KESTREL to Build

- The sanitization methods in `infra/response/spillage.yaml`, which the check holds to the media rule (RS-3.5.3).
- IRP Section 6's sanitization paragraph.

## Limits and Open Terms

- The direction is standing, not final. The PSO confirms the method for each spill once the original classification authority has determined the classification.
- Destruction of classified media follows the PSO's own procedures and evidence of destruction, which the incident record cites.
