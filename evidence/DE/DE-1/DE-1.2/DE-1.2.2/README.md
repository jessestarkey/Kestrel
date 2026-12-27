# DE-1.2.2: Adversary Emulation Exercise Planning and Execution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DE-1.2](https://github.com/jessestarkey/Kestrel/issues/1089) |
| Issue | [#1091](https://github.com/jessestarkey/Kestrel/issues/1091) |
| Performed by | Marcus Oyelaran, ISSM, with the owning teams' leads and the penetration testing provider |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-8(2) (full) |

## What Was Done

The annual campaign emulates one actor the threat landscape register tracks, from that actor's recorded tradecraft. The first, EMU-2030-01, emulates TA-01, the actor collecting on unmanned ISR programs. Its plan runs from a document lure to a consenting test engineer, through reuse of the harvested credential, to persistence in a consented application. The ISSM scopes each campaign, so the PMO ISSE, who wrote the design under test, never scopes its own check.

The rules of engagement add to the penetration testing rules in two ways. First, every owning team agrees them and their stop conditions, while only the ISSM, the teams' leads, and the provider know the window. Second, the provider keeps a log of every action to the minute, so each miss is matched to the telemetry before it ages out. The fleet is reached only on spare equipment or the simulator.

EMU-2030-01 is scheduled for 2030-05-04 to 2030-05-22. No campaign has run, and no result is recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The emulation record's campaigns](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_emulation.py), with its test | Real, in this repository |
| [The threat landscape register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/landscape.yaml), which names TA-01 and its techniques | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Adversary emulation campaign | Real, in this repository |
| [The provider's acceptance of ROE-EMU-2030-01](delivery-emulation-scope.md) | Notional |
| The campaign's execution log and report | Notional, not yet due |

## How It Was Verified

- `check_emulation.py` rule (5) holds each campaign to an actor the landscape tracks, techniques that actor is recorded using, rules the ISSM approved, and the provider's acknowledgment. Its test rejects a campaign against an untracked actor, a campaign entry, techniques the actor does not use, and rules approved by someone else.
