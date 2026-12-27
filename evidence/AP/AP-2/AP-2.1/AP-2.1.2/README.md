# AP-2.1.2: AI-Powered Code Security Assistant Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-06-22, on the demo clock |
| Story | [AP-2.1](https://github.com/jessestarkey/Kestrel/issues/504) |
| Issue | [#506](https://github.com/jessestarkey/Kestrel/issues/506) |
| Performed by | Owen Pritchard, Platform Team, with Priya Raman, ISSO |
| Approved by | [CCB-2027-187](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The KESTREL Security Assist extension adds a code action to each SonarQube for IDE finding in the developer's editor. It shows the coding agent's candidate fix as a preview, which the developer applies or discards.

The extension sends one finding and at most 40 lines to the coding agent service over F54, which only the developer VDI pool can use. The service calls the foundation model through the AI gateway as the existing coding-agent principal, so there is no new identity or path to a model.

The service refuses a secret finding before any call is made. It also refuses an answer that cites another rule or edits outside the lines sent, and it writes, commits, and pushes nothing.

The assistant is a scope of AIUC-007 in the use case inventory, with its own prompt, PRM-005. It stays out of use until the board decides the wider scope, and the fallback is the developer's own fix from the rule description.

Items to confirm on a live system:
- That the code action reads SonarQube for IDE's diagnostics on the VS Code release the VDI image pins.
- That a commit applying a candidate fix carries the AI-Assisted-By trailer.
- That a laptop outside the VDI pool cannot reach the service.

## Artifacts

| Artifact | Kind |
|---|---|
| [The plugin register, assistants](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/ide/plugins.yaml) | Real, in this repository |
| [The IDE check, rule (7)](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_ide.py) | Real, in this repository |
| [The VDI extension policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/harden-vdi.ps1) | Real, in this repository |
| [The assistant logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/security_assist.py) | Real, in this repository |
| [The gateway completion](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/completion.py) | Real, in this repository |
| [The task test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_security_tasks.py) | Real, in this repository |
| [The prompt, PRM-005](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/code-security-assist.md) | Real, in this repository |
| [The AIUC-007 scopes](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) | Real, in this repository |
| The extension build in platform/vscode-security-assist | Notional |

## How It Was Verified

- The test confirms the call goes to the gateway endpoint that config.toml names, with the broker token, the developer, and no key.
- The test confirms a secret finding never reaches the model and a window over 40 lines is refused.
- The test refuses an answer that cites another rule or patches outside the lines sent, and it falls back when the gateway fails.
- The IDE test refuses an assistant that sends code elsewhere or over a flow that nothing allows.
