# GV-5.8.5 Model Assessment Evidence Annex, Package PKG-2030-01

> **Notional system.** KESTREL is fictional. This annex shows what a model evidence annex holds when no model has yet completed Certification to Field.

| Field | Value |
|---|---|
| Package | PKG-2030-01, submitted 2030-04-15 |
| Compiled | 2030-04-10, on the demo clock, with the ISSM's other artifacts |
| Prepared by | Ingrid Solberg, ML lead, with Jordan Ellery, PMO ISSE |
| Answers | Requirement R13, item 8 of What the ATO Package Must Hold, and milestone 1 of POAM-2030-002 |
| Basis | The SCA's [AI testing results](../../../../RK/RK-1/RK-1.6/RK-1.6.1/delivery-ai-testing-results.md) of 2030-01-07 to 2030-01-25, and the Artificial Intelligence focus area records they examined |

## What This Annex States

No AI use case is certified, and none is in operational use. Each use case's annex therefore holds the evidence that exists today and names what is missing. The SAR's SAR-2030-002 finds the same gap, and POAM-2030-002 holds it. The program asks the AO to authorize the hosting system with every AI use case excluded from operational use until it is certified, as the RAR's decision recommends.

When a use case completes Certification to Field, the ML lead replaces its row with its full annex before it is fielded. The replacement goes to the AO as a package update under Ongoing Authorization's triggers.

## The Annex for Each Use Case

| Use case | Tier | T&E plan and results | Validation report | Model card | Red team sign-off | Risk acceptances |
|---|---|---|---|---|---|---|
| AIUC-001 Onboard detection | High | Plan in Part A, no result, since no candidate is signed | None | Template for KMOD-001, no version | None | None |
| AIUC-002 Cloud detection | Moderate | Plan in Part A, no result, for the same reason | None | Template for KMOD-002, no version | None | None |
| AIUC-003 Imagery sanitizing | High | Plan in Part A, no result, for the same reason | None | Template for KMOD-003, no version | None | None |
| AIUC-004 LLM analyst assistant | Moderate | JBR-2029-001 and INJR-2029-001 passed, with JBF-2029-001 and INJF-2029-001 open on POAM-2030-013 and POAM-2030-015 | None | Not applicable, a managed model | None | ACC-2028-006, expired 2030-03-31 |
| AIUC-005 Mission-planning agent | High | JBR-2029-002 and INJR-2029-002 passed, with JBF-2029-002 and INJF-2029-002 open on POAM-2030-014 and POAM-2030-016 | None | Not applicable, a managed model | None | ACC-2028-006, expired 2030-03-31 |
| AIUC-006 AI-assisted alert triage | Low | JBR-2029-003 and INJR-2029-003 passed, with no finding | None | Not applicable, a managed model | None | ACC-2028-006, expired 2030-03-31 |
| AIUC-007 Coding agent | Moderate | JBR-2029-004 and INJR-2029-004 passed, with INJF-2029-003 open on POAM-2030-017 | None | Not applicable, a managed model | None | ACC-2028-006, expired 2030-03-31 |

The T&E plans are the [AI Cyber T&E Plans](https://github.com/jessestarkey/Kestrel/wiki/AI-Cyber-T-and-E-Plans) page, generated from the robustness, jailbreak, and injection registers. The model cards are in `tools/ai/model-cards.yaml`, which holds each detection model's authored half and no accepted version. The red team exercise RT-2029-01 has not reported since its due date of 2029-09-14, as `tools/pentest/red-team.yaml` records. Certification records would sit in `tools/ai/certification.yaml`, which holds none.

## Since the SCA Tested

The SCA tested the build as the repository stood on 2029-12-31. Since then, JBF-2029-001 moved to fixed under the content filter source change in `infra/model-serving/content-filters.yaml`, with its validation still pending. The finding stays open on POAM-2030-013 until a validation run passes.

ACC-2028-006 covered the four language model use cases. It expired on 2030-03-31 with no renewal decision recorded. None of those use cases is in operational use, so no use rests on it, but none can be certified until its risk is accepted again or treated.
