# AP-1.4.1: Threat Modeling Methodology Standardization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-23, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#495](https://github.com/jessestarkey/Kestrel/issues/495) |
| Performed by | PMO ISSE, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SA-15 (partial), SA-15(8) (partial) |

## What Was Done

KESTREL threat-models with Threagile and the program's own methodology, which adds IL5 rules and a risk engine that cites MITRE ATLAS for AI. The methodology, its risk rules, and its templates are imported into the program repository's `threat-models` folder at a recorded commit of the methodology's own repository. Intake's checklist questions are compared with that copy on every change.

The asset libraries a model copies from now describe KESTREL's own estate rather than a generic one. Every resource the infrastructure code declares is its own technical asset, generated from the code with a trace to its declaration, as are the networks, clusters, namespaces, segments, and node pools. The two hub firewalls, the load balancer in front of them, each private endpoint, each vault and database server, and each cluster add-on therefore appear separately. Components with no infrastructure code yet, such as the aircraft and the data center hardware, are written by hand, one asset per kind, and each names the system component or managed service it stands for. A team starts from these libraries and from the closest existing model, never from a blank page. Each private endpoint uses the private-endpoint technology, so the engine treats it as a hop that carries traffic rather than as the service behind it. The methodology is documented in ASP Section 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The methodology's documentation](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/docs) and [risk engine](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/models/central-security-repo/core-policies) | Real, in this repository |
| [The asset libraries](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/models/central-security-repo/libraries), [their builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/build_libraries.py), [their check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_libraries.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_check_libraries.py) | Real, in this repository |
| [ASP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling), version 1.6 | Real, in this repository |
| [Decisions CCB-2027-064 to CCB-2027-066](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The library check confirms the generated libraries match the infrastructure code, every enum field holds a value Threagile accepts, and every tag is in the tag library.
- It confirms all 63 system components and 16 managed services trace to a library entry, and every trace names a real component or service. It resolves all 152 traces to declarations in the code, including each for_each key, and fails if two entries claim one declaration. A test proves 17 broken libraries are rejected.
- The intake check confirms the intake questions match the imported methodology's checklist, and that the methodology copy exists at a recorded commit. The risk engine's 73 unit tests pass. All run in the Validate infrastructure workflow.
