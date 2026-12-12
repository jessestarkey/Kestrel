> **Notional system.** KESTREL is fictional. This page stands in for the approved AI component catalog in KESTREL's self-hosted Confluence. Its vetting evidence is invented. Product and license facts come from each publisher's documentation.

# KESTREL Approved AI Component Catalog

This catalog lists the model checkpoints, datasets, libraries, guardrail models, and model registries KESTREL may use. The model registry, each AI-BOM, and the intake record link to it. The ML Team lead curates it, and the AI/ML Governance Review Board approves each addition.

**NIST Control Mapping:** SA-15 (partial), held through AI-1.4.

*Traces to AI-1.4.1.*

**How it is kept.** The page is generated from [`catalog.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/catalog.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_catalog.py) in the Validate infrastructure workflow confirms that every entry answers its category's criteria from [AISP Section 2](AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) and that the board approved it. It also confirms that every model in the use case inventory relies only on approved entries.

---

## Vetting Criteria

| Category | Criteria |
|---|---|
| Model publisher or checkpoint | Provenance, vulnerability history, ModelScan result, and MITRE ATLAS results from KESTREL's own tests |
| Dataset | Provenance, classification, payload vendor terms, and whether KESTREL trusts its labels |
| Library or framework | Known vulnerabilities, hash verification, and maintenance activity, as the ASP sets for every component |
| Guardrail model or model registry | The model publisher criteria, plus the vendor terms in this section where it is hosted |

## Model publisher or checkpoint

### Azure OpenAI chat completion model

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | Microsoft, through the Azure OpenAI catalog in Azure Government |
| Source | The Azure OpenAI deployment in ML Prod, inside the provider's IL5 authorization |
| Version | Pinned on each deployment, and re-tested under AISP Section 3 before it changes |
| Used by | Foundation model deployment |
| Provenance | Hosted by the provider in KESTREL's own tenant. No weights leave the provider. |
| Vulnerability history | Tracked through the provider's security advisories and the FedRAMP High package KESTREL inherits. |
| ModelScan result | Not applicable, since no weights are downloaded. |
| MITRE ATLAS results | The use cases' Section 3 tests, run before each is certified. |

### Azure OpenAI embedding model

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | Microsoft, through the Azure OpenAI catalog in Azure Government |
| Source | The Azure OpenAI embedding deployment in ML Prod, inside the provider's IL5 authorization |
| Version | Pinned on each deployment, and re-tested under AISP Section 3 before it changes |
| Used by | Embedding model |
| Provenance | Hosted by the provider in KESTREL's own tenant. No weights leave the provider. |
| Vulnerability history | Tracked through the provider's security advisories and the FedRAMP High package KESTREL inherits. |
| ModelScan result | Not applicable, since no weights are downloaded. |
| MITRE ATLAS results | The analyst assistant's retrieval tests under AISP Section 3, run before it is certified. |

### torchvision Faster R-CNN ResNet-50 FPN v2 pretrained weights

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | The PyTorch project, published with torchvision |
| Source | Downloaded once from download.pytorch.org through intake, checked against its published digest, and stored in the model registry. No build fetches weights from the internet |
| Version | The COCO weights that torchvision 0.20 publishes, by SHA-256 digest |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models, Person-detection model |
| Provenance | Published by the PyTorch project with a recorded digest, which the registry entry carries. |
| Vulnerability history | No advisories against the weights. They ship as a pickle, so they are scanned and converted to safetensors on import, and only the safetensors copy is used. |
| ModelScan result | Clean on the pickle before conversion, kept with the registry entry. |
| MITRE ATLAS results | None yet, since the detection models are still in development. Their Section 3 tests run before each is certified. |
| Note | The code is BSD-3-Clause. The weights are trained on COCO, whose images keep their owners' terms, so program counsel cleared their use as a starting checkpoint for derived models only. |


## Dataset

### KESTREL's own EO/IR and RF collection

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | KESTREL, from its own aircraft and ground stations |
| Source | The mission data lake in the data center |
| Version | Each training snapshot, by its lineage record |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models, Person-detection model |
| Provenance | Collected by KESTREL's fleet, with each file's lineage from sensor to lake. |
| Classification | CUI, handled under the data lake's labels. |
| Payload vendor terms | Not applicable to KESTREL's own collection. |
| Label trust | Labels come from KESTREL's analysts and are sampled for review before each training snapshot. |

### Payload vendor reference signatures

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | The EO/IR and RF payload vendors, under their contracts |
| Source | Vendor intake into the mission data lake |
| Version | Each vendor delivery, by its manifest |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models |
| Provenance | Delivered under contract with a signed manifest for each delivery. |
| Classification | CUI, with the vendors' proprietary markings kept. |
| Payload vendor terms | The contracts allow training detection models for KESTREL's use, including models fielded on aircraft, and bar any release to partners. |
| Label trust | Trusted as delivered, since each signature is the vendor's own measurement of its payload. |


## Library or framework

### PyTorch

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | The PyTorch Foundation |
| Source | Artifactory's PyPI remote, as the torch distribution |
| Version | As each lock file pins, by hash |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models, Person-detection model |
| Known vulnerabilities | Checked by Xray on every merge request and every build. |
| Hash verification | Every lock file pins the distribution's hash, and pip refuses a mismatch. |
| Maintenance activity | Released and maintained by the PyTorch Foundation on a regular cadence. |

### torchvision

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | The PyTorch Foundation |
| Source | Artifactory's PyPI remote |
| Version | As each lock file pins, by hash |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models, Person-detection model |
| Known vulnerabilities | Checked by Xray on every merge request and every build. |
| Hash verification | Every lock file pins the distribution's hash, and pip refuses a mismatch. |
| Maintenance activity | Released with each PyTorch release. |

### safetensors

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | Hugging Face |
| Source | Artifactory's PyPI remote |
| Version | As each lock file pins, by hash |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models, Person-detection model |
| Known vulnerabilities | Checked by Xray on every merge request and every build. |
| Hash verification | Every lock file pins the distribution's hash, and pip refuses a mismatch. |
| Maintenance activity | Actively maintained, and the format holds tensors only, with no executable code. |

### ONNX Runtime

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | Microsoft |
| Source | Artifactory's PyPI remote |
| Version | As each lock file pins, by hash |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models |
| Known vulnerabilities | Checked by Xray on every merge request and every build. |
| Hash verification | Every lock file pins the distribution's hash, and pip refuses a mismatch. |
| Maintenance activity | Released by Microsoft on a regular cadence. |


## Guardrail model or model registry

### Artifactory's model registry

| Field | Value |
|---|---|
| Status | Approved, AIRB-2028-001 |
| Publisher | JFrog, as part of the Artifactory instance KESTREL runs |
| Source | Artifactory in Platform Prod |
| Version | The Artifactory release the Platform Team runs |
| Used by | Onboard EO/IR and RF detection models, Cloud EO/IR and RF detection models, Person-detection model |
| Provenance | Runs inside KESTREL's boundary on the Platform Team's Artifactory instance. |
| Vulnerability history | Tracked under the VPMP with the rest of Artifactory. |
| ModelScan result | Not applicable to the registry itself. It holds each model with its scan result. |
| MITRE ATLAS results | Not applicable to the registry itself. |
| Vendor terms | Self-hosted under KESTREL's JFrog subscription, so no data leaves the boundary. |

No guardrail model is approved yet. The first agent use case to need one brings its candidate through the request path in AISP Section 2.
