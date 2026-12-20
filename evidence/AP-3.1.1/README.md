# AP-3.1.1: Masked and Synthetic Test Data Generation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3(2) (partial) |

## What Was Done

The Data Team defined how each lower environment gets its data, in the [test data register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.yaml), and built the [masking tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.py).

- **Environments.** Each mission team's dev/test spoke takes sanitized sets, the Platform spoke takes synthetic data only, and ML Dev/Test holds live training data under an approval.
- **Where sets are built.** Each sanitized set is built inside its own team's zone, so the vendor split holds, and reaches the spoke over F23.
- **Field classes.** Identifiers become keyed HMAC-SHA-384 tokens, so joins still work. Free text goes through the Presidio settings DMP Section 4 already uses. Times and locations are generated from the column's own distribution rather than shifted. Frames must carry a blur or crop record.
- **Schedule.** Each set is rebuilt weekly, so it follows schema changes.

A field the set does not classify never leaves the zone. DMP Section 5 now describes the test data rules.

## Artifacts

| Artifact | Kind |
|---|---|
| [The test data register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.yaml) | Real, in this repository |
| [The masking tool and check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.py) | Real, in this repository |
| [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_testdata.py) | Real, in this repository |
| The weekly sanitized sets in each dev/test spoke | Notional, would exist in a live system |

## How It Was Verified

- The [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_testdata.py) confirms a repeated identifier keeps one token, no original survives, generated values stay within the column, an unclassified field is dropped, and an unreviewed frame is refused.
- The check confirms every dev/test spoke has an entry, every technique is one the privacy officer approved, and every set is built in its own team's zone and reaches its spoke over F23. Its broken cases are rejected.
