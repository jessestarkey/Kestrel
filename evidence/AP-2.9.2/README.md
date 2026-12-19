# AP-2.9.2: Client-Side Script Integrity and Third-Party Tag Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7 (partial) |

## What Was Done

The analyst portal, the signals workbench, and the LLM analyst assistant serve all their own client code, so no third-party script, font, or analytics tag loads. Application Gateway now sets a content security policy on every response from these three hosts, through a rewrite conditioned on the host. The policy allows code only from the application's own origin and blocks framing, plugins, and form posts elsewhere. COTS products behind the edge keep the policy their vendors set, since a gateway-wide policy would break them.

Each web application's pipeline now runs a client code gate on its built assets. It fails any script, stylesheet, font, or module import from another origin, which could pass only with a SHA-384 or SHA-512 integrity digest, a crossorigin attribute, and an origin the policy allows.

## Artifacts

| Artifact | Kind |
|---|---|
| [The edge configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf), its [variables](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/variables.tf), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/tests/edge.tftest.hcl) | Real, in this repository |
| [The client code gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/client_code_gate.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_client_code_gate.py), and [the template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/client-code.gitlab-ci.yml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, client-side code | Real, in this repository |
| The policy header on each first-party response | Notional, confirmed on the live gateway |

## How It Was Verified

- The edge test passes 20 runs, among them one that confirms the policy rewrite covers exactly the first-party hosts and one that rejects an unknown client code value.
- The gate's test passes 15 cases, among them an external script with no digest, a SHA-256 digest, a missing crossorigin attribute, and a CSS import from another origin.
- On a live system, the Platform Team confirms the rewrite's host condition and the header on a first-party response, since the provider's variable spelling was not read from the registry.
