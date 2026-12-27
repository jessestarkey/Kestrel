# AP-2.2.1: Secure Coding Standard Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [AP-2.2](https://github.com/jessestarkey/Kestrel/issues/508) |
| Issue | [#509](https://github.com/jessestarkey/Kestrel/issues/509) |
| Performed by | PMO ISSE, with the Platform Team and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-096](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial) |

## What Was Done

The secure coding standard is now a file that a reviewer and the pipeline both read, rather than prose alone. It has four parts:
1. the approved languages and their frameworks, the same seven languages the ASP's table approves
2. eight prohibited patterns, each with the weakness it prevents and what enforces it
3. eleven required patterns, one for each flaw class KESTREL's stack produces, such as binding every query value as a parameter
4. the error handling rules (AP-2.2.4) and the native build profiles (AP-2.2.3)

The entries come from the Application Security and Development STIG, OWASP ASVS 5.0, and the OpenSSF compiler hardening guide. Writing the standard down added one prohibition the ASP lacked: the unbounded C string functions `gets`, `strcpy`, `strcat`, `sprintf`, and `vsprintf`, since C and C++ are approved for vendor SDKs. The Rust entry now names the `SAFETY:` comment Clippy looks for.

Twenty-three Semgrep-syntax rules carry the patterns a tool can find. The program ruleset passes them to GitLab Advanced SAST, its Rust job, and the Semgrep analyzer for C and C++, keeping each analyzer's default rules. Each rule is ERROR, which GitLab reports as High, so the existing approval policy holds a merge request that adds a finding until the PMO ISSE approves it. The two prohibitions no pattern can judge rest on other controls: secrets on push protection (AP-2.4) and Rust unsafe blocks on Clippy and code owner review.

No application team has started building, so the standard has produced no findings yet. The PMO ISSE reviews it each year against the flaw classes SAST and the penetration tests report most often.

Items to confirm on a live system:
- That Advanced SAST and its Rust job report the custom rules beside their defaults, and that GitLab rates an ERROR rule as High, on the first project's scan.
- That each project carries `.gitlab/kestrel-coding-standard.yml` beside its ruleset.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secure coding standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/standard.yaml) | Real, in this repository |
| [The Semgrep-syntax rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/semgrep/coding-standard.yml), with test files in six languages | Real, in this repository |
| [The program ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/sast-ruleset.toml), passing the rules to three analyzers | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/check.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/test_check.py) of broken settings | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first annual review | Notional |

## How It Was Verified

- `semgrep --test` (Semgrep 1.188.0) passes all 23 rules against the test files, each matching the lines marked `ruleid` and none marked `ok`.
- `python infra/policy/coding-standard/check.py` passes, and its test rejects 15 broken copies, such as a prohibition the ASP does not list or a rule that would not block a merge.
- `python infra/policy/sast/check.py` still passes with the new ruleset sections.
- GitLab's documentation on customizing rulesets confirms that file passthroughs apply to Advanced SAST. It also confirms that `keepdefaultrules` keeps the default rules, and that the Semgrep analyzer stops scanning the languages Advanced SAST covers apart from C and C++.
