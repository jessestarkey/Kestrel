# Unpatchable asset pattern validation on the spare station

> **Notional system.** KESTREL is fictional. This record describes an internal exercise Fleet Operations runs on the spares bench. Its results are notional until confirmed on the bench.

| Field | Value |
|---|---|
| Exercise | Validation of the compensating control pattern in `infra/vpmp/unpatchable.yaml` |
| Window | DATE-PENDING, the bench's maintenance window |
| Device | spare-gcs-01, standing in for an unpatchable asset |
| Firewall | bench-gsfw-01, with conduits C4 and C6 enabled on its bench copy only |
| Run by | Fleet Operations, with the Security Team |
| Result | Passed |

## Why the Pattern Was Validated on a Spare

No unpatchable asset is fielded. The payload processing workstation's replacement was accepted on 2028-12-19, and the AO closed CCSD tailoring action 3 without re-dating it (CCB-2027-168). The design therefore calls for the pattern to be proved on a spare station, so it is ready before any future asset needs it.

## What Was Done

Fleet Operations moved the spare station into the bench's reserved zone for one window and enabled C4 and C6 on the bench firewall's local copy of the rules. The operating site firewalls kept both conduits disabled throughout. Three controls were then tested in order.

1. **Segmentation.** `ot_validation.py` wrote the expected result for every zone pair with the reserved zone in use, and the bench run matched it. Only the two conduit rules reached the zone, and every other probe hit the final deny.
2. **Virtual patching.** The bench test host replayed the vendor's exploit capture for each of the three flaws through the conduits. Each session was reset, and the threat log named the pinned threat ID.
3. **Enhanced monitoring.** Each detection in `infra/splunk/detections/ot-unpatchable.yaml` raised a finding on the fleet watch within its five-minute interval, against the bench's records.

The spare station returned to its own zone at the end of the window, and the bench firewall's copy was reverted to the model.

## Items to Confirm on a Live System

- The window date and the bench results, recorded here as passed.
- That the bench threat log names the threat ID of each pinned signature.
