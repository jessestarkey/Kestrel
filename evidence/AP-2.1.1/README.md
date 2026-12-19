# AP-2.1.1: IDE Plugin/Tool Selection and Rollout

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Priya Raman, ISSO), with the performer's endpoint team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(1) (partial) |

## What Was Done

The Security Team selected SonarQube for IDE in standalone mode as the one IDE security plugin, on Visual Studio Code 1.96 or later. Language coverage decided the choice. It analyzes Go, Python, TypeScript, Java, and C and C++, which are all the coding standard's approved languages except Rust, and it detects secrets.

The register records the plugins, the languages each covers, and the alternatives rejected. Rust is checked only in the pipeline, since the plugin has no Rust analyzer. JetBrains editors are not supported, because Sonar's documentation does not show how to turn off the plugin's telemetry there.

Developers work on performer laptops, so the performer's device management installs the plugins and writes the managed settings file. That file turns off the editor's and the plugin's telemetry, binds no SonarQube server, stops extensions updating themselves, and allows only the register's extensions. The performer reported the rollout and its coverage in a Notional delivery. Sonar's extension manifest and documentation confirmed the setting names, the standalone languages, and that telemetry sends no source code.

## Artifacts

| Artifact | Kind |
|---|---|
| [The IDE plugin register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/ide/plugins.yaml) and [managed settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/ide/vscode-settings.json) | Real, in this repository |
| [The IDE check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_ide.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/test_check_ide.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, IDE security plugins | Real, in this repository |
| [The performer's rollout and coverage report](delivery-performer-rollout.md) | Notional delivery |
| The performer's device management profile on each laptop | Notional |

## How It Was Verified

- The IDE check confirms every approved language is covered by a plugin or named as pipeline-only, that pipeline-only languages are in the SAST coverage, and that the settings allow exactly the register's extensions with telemetry off.
- Its test rejects 15 broken copies, among them a plugin in connected mode, a plugin that sends code, telemetry turned on, and an approved language left uncovered.
- On a live system, the performer confirms the C and C++ analyzer's post-install download carries no KESTREL code, as the delivery records.
