# AP-2.2.3: Compiler and Linker Hardening Flag Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [AP-2.2](https://github.com/jessestarkey/Kestrel/issues/508) |
| Issue | [#511](https://github.com/jessestarkey/Kestrel/issues/511) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-096](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial), SI-16 (partial) |

## What Was Done

Every build that produces native code now has a template for its language and a check on what it produced. The template sets the coding standard's flags in the variables each toolchain reads:
- C and C++ use the OpenSSF guide's recommended flags with GCC Toolset 14 on KESTREL's UBI 9 base, plus its x86_64 control-flow flag and position-independent executables.
- Go builds position-independent executables, and a Go build that links C code links externally with full relocation read-only.
- Rust's defaults already give position independence and full relocation read-only, and Clippy refuses an unsafe block with no `SAFETY:` comment.

A verify job then reads each produced ELF binary and fails the build when it lacks a property its profile requires. The six properties are position independence, full relocation read-only, a non-executable stack, stack protection, fortified functions, and control-flow protection. The check reads the binary rather than the build script, since vendored code and toolchain upgrades drop flags silently. A target that cannot carry a property needs a waiver in the hardening waiver register (AP-2.16.2), which the job honors until it expires.

The profiles were set from builds, not assumptions. GCC 11, the UBI 9 default, lacks `-D_FORTIFY_SOURCE=3` and `-fstrict-flex-arrays=3`, so the standard names GCC Toolset 14. Go's own linker marks relocations read-only only in part, so a pure Go build is held to position independence and a non-executable stack.

No team builds native code yet, so no toolchain image exists, and the template waits for the first native project.

Items to confirm on a live system:
- The first native project's build passing the verify job with its toolchain image.

## Artifacts

| Artifact | Kind |
|---|---|
| [The native build template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/native-hardening.gitlab-ci.yml) | Real, in this repository |
| [The binary check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/binary_hardening.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_binary_hardening.py) | Real, in this repository |
| [The two compiled fixtures and their build script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/fixtures/hardening/) | Real, in this repository |
| [The build profiles](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/standard.yaml) in the coding standard | Real, in this repository |
| The first toolchain image and its verified build | Notional |

## How It Was Verified

- The c profile's flags build `hello.c` on UBI 9 with GCC Toolset 14.2.1, and `readelf` shows PIE, BIND_NOW, and the IBT and SHSTK properties the check reports.
- `python infra/pipeline/scripts/test_binary_hardening.py` passes. The hardened fixture carries all six properties and the bare one none, and six broken copies of the hardened binary, each missing one property, all fail. A live waiver lets the bare binary pass, while an expired one or another project's does not.
- Go 1.25.14 and Rust 1.100.1 builds, run through the check, gave the results the go and rust profiles rely on. An internal-linked Go PIE lacks immediate binding, an externally linked one has it, and Rust's default has all three of its properties.
- `python infra/policy/coding-standard/check.py` confirms the template's flags match the profiles.
- The flag list and minimum compiler versions follow the OpenSSF Compiler Options Hardening Guide for C and C++, dated 2026-08-20.
