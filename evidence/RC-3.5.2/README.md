# RC-3.5.2: Fail-Safe/Degraded-Mode Operational Training and Drills

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RC-3.5](https://github.com/jessestarkey/Kestrel/issues/1335) |
| Issue | [#1337](https://github.com/jessestarkey/Kestrel/issues/1337) |
| Performed by | Fleet Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-3, CP-3(1) |

## What Was Done

Contingency and Degraded-Mode Operations at KESTREL is the training every contingency role takes. It covers the seven roles on the CP's roster and four process roles, namely operators, planners, analysis leads, and release leads. Each role's content is listed, so an operator learns local sign-in and the sortie log while the fallback authority learns to declare and end a fallback.

A person trains within 30 days of taking a role, again whenever a procedure, a trigger, or a system under it changes, and each year. Completions go through the service desk's Training Completion request type, the record every other course uses. The content is reviewed after every drill and every real activation.

Each of the five triggers has a drill scenario drawn from a disruption KESTREL credibly faces, such as a regional fiber cut or the planning agent's model being withdrawn. Drills run as tabletops, on the simulator, or on the spare station, never on a live station. The first opens in 2029-02, and each drill's findings enter the improvement register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fallback register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/fallback.yaml), training and drills sections, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check_fallback.py) | Real, in this repository |
| [CP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#5-restoration-testing-and-manualdegraded-mode-fallback), training and drills | Real, in this repository |
| Training completion records in the service desk | Notional |

## How It Was Verified

- The check confirms every roster role takes the training, within 30 days, on change, and each year, with its content reviewed after drills.
- It confirms every trigger has a drill each year, none runs on a live station, and the first opens after Phase 2 ends.
