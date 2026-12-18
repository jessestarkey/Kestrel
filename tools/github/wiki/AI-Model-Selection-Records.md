> **Notional system.** KESTREL is fictional. This page stands in for the model selection records in KESTREL's self-hosted Confluence. Its assessments and decisions are invented. License and availability facts come from each publisher's documentation.

# KESTREL AI Model Selection Records

Each record shows how KESTREL chose a model. It lists every candidate considered, its answer to each selection criterion, the risks assessed for each shortlisted one, the residual risks accepted, and the board decision that approved the choice.

**NIST Control Mapping:** RA-3(1) (partial), SA-4 (partial), SR-5(2) (partial), and SR-6 (partial), held through AI-1.3.

*Traces to AI-1.3.1, AI-1.3.2, and AI-1.3.3.*

**How it is kept.** The page is generated from [`selections.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/selections.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_selection.py) in the Validate infrastructure workflow confirms that every candidate answers the criteria in [AISP Section 2](AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance), and that every shortlisted one has a risk assessment. It also confirms each selection is a catalog entry the board approved.

---

## Detection model, version 1

**Covers:** onboard-detection, cloud-detection. **Selected:** torchvision Faster R-CNN ResNet-50 FPN v2 pretrained weights. **Approved:** AIRB-2028-002.

| Criterion | torchvision Faster R-CNN ResNet-50 FPN v2, COCO weights | Ultralytics YOLO detection weights | DETR ResNet-50 |
|---|---|---|---|
| Publisher | The PyTorch project, which publishes each weights file with its SHA-256 digest and handles security reports through the PyTorch Foundation. | Ultralytics, a company that publishes the code and weights together. | Meta's research team, through its public repository. |
| Training data | COCO, a public dataset whose composition and annotation are documented. | COCO, as the publisher documents. | COCO, as the publisher documents. |
| Licensing | The code is BSD-3-Clause. The COCO images keep their owners' terms, which program counsel cleared for a starting checkpoint of derived models only. | AGPL-3.0 unless an enterprise license is bought, which would put source obligations on derived models fielded to partners. | Apache-2.0, with no source obligation on derived models. |
| Format | Published as a pickle, so it is scanned with ModelScan and converted to safetensors on intake, and only the converted copy is used. | Published as pickled PyTorch files. | Published as a pickled PyTorch file. |
| Support | Kept with each torchvision release, and the digest pinned in the registry does not change. | Frequent releases, with each major version replacing the last. | A research release with no maintenance commitment. |
| Evidence | A published digest and a documented training recipe, with no signature. | Published weights with no signature. | Published weights with no digest manifest or signature. |
| Fit | A two-stage detector that fine-tunes well from few labeled frames and exports to ONNX for the aircraft's processors. | Fast one-stage detection that suits the aircraft. | A transformer detector that needs long fine-tuning schedules and more labeled frames than KESTREL holds before the ATO. |
| Shortlisted | Yes | No. Not shortlisted, since the license fails the Licensing criterion for models KESTREL may field to partners. | Yes |

**Risk assessment.**

- **torchvision Faster R-CNN ResNet-50 FPN v2, COCO weights.** Supply chain: A pickle from a public download host, so a substituted file is the exposure. The published digest, ModelScan, and conversion close it on intake. License: Derived models carry no source disclosure obligation. Counsel's clearance limits the weights to a starting checkpoint. Corpus attested: The publisher documents COCO as the training set. Accepted: No attestation that the published weights were trained only on COCO.
- **DETR ResNet-50.** Supply chain: A pickle from a research repository with no published digest, so its integrity rests on the download alone. License: Apache-2.0 imposes notice only. Corpus attested: The paper names COCO. Accepted: No support commitment and no integrity evidence for the weights.

**Residual risks accepted.**

- The selected weights carry no signature, so their trust rests on the published digest and KESTREL's own scan. Owner: ML Team lead.
- The weights' training corpus is attested by documentation only. Owner: ML Team lead.

## Person detection model, version 1

**Covers:** person-detection. **Selected:** torchvision Faster R-CNN ResNet-50 FPN v2 pretrained weights. **Approved:** AIRB-2028-002.

| Criterion | torchvision Faster R-CNN ResNet-50 FPN v2, COCO weights | Trained from scratch on KESTREL's collection |
|---|---|---|
| Publisher | The PyTorch project, which publishes each weights file with its SHA-256 digest. | KESTREL's ML Team. |
| Training data | COCO, which labels people as one of its classes. | KESTREL's own collection only. |
| Licensing | BSD-3-Clause code, with the COCO weights cleared by counsel for derived models only. | None beyond the payload vendors' terms. |
| Format | Scanned and converted to safetensors on intake. | Safetensors from the first run. |
| Support | Kept with each torchvision release. | KESTREL's own. |
| Evidence | A published digest and a documented training recipe, with no signature. | KESTREL's run records and AI-BOMs. |
| Fit | Already detects people, so fine-tuning reaches the 99 percent recall condition with fewer labeled frames. | Needs far more labeled people than the collection holds before the ATO, so recall would fall short of the condition. |
| Shortlisted | Yes | Yes |

**Risk assessment.**

- **torchvision Faster R-CNN ResNet-50 FPN v2, COCO weights.** Supply chain: The same checkpoint as the detection models, closed on intake by digest, ModelScan, and conversion. License: No source obligation on the derived model. Corpus attested: The publisher documents COCO. Accepted: COCO's images of people come from public photographs whose subjects were not asked. The model is trained to find people, never to identify them.
- **Trained from scratch on KESTREL's collection.** Supply chain: None outside KESTREL's pipeline. License: None. Corpus attested: Every record's lineage is KESTREL's own. Accepted: Nothing.

**Residual risks accepted.**

- The base was trained on public photographs of people, so the model's first layers carry features learned from them. Owner: Privacy officer.

## Embedding model, version 1

**Covers:** embedding. **Selected:** Azure OpenAI embedding model. **Approved:** AIRB-2028-002.

| Criterion | Azure OpenAI text-embedding-ada-002, version 2 | Azure OpenAI text-embedding-3-large | BAAI bge-large-en-v1.5, self-hosted |
|---|---|---|---|
| Publisher | Microsoft, through the Azure OpenAI catalog in Azure Government. | Microsoft, through the Azure OpenAI catalog in Azure Government. | The Beijing Academy of Artificial Intelligence, through Hugging Face. |
| Training data | Not disclosed by the provider. | Not disclosed by the provider. | Partly described in the model card and paper. |
| Licensing | The provider's product terms, under which KESTREL's prompts are not used for training. | The provider's product terms. | MIT, with no obligation on derived models. |
| Format | Not applicable, since no weights leave the provider. | Not applicable. | Published in safetensors. |
| Support | The provider publishes a retirement date for each model version. | The provider publishes a retirement date for each model version. | A research release with no support commitment. |
| Evidence | The provider's FedRAMP High package and IL5 authorization, which KESTREL inherits. | The provider's authorization package. | A model card, with no signature. |
| Fit | Deployable in both US Gov regions under regional Standard deployment, so both ends of the circuit keep their own index. | Offered under regional Standard deployment only in US Gov Arizona, so the second region would need a Data Zone deployment. | Would need its own serving path in ML Prod. |
| Shortlisted | Yes | No. Not shortlisted, since a Data Zone deployment's place inside the IL5 authorization is unconfirmed, which fails the residency term in this section. | No. Not shortlisted. A self-hosted embedding model adds a serving path to build and test for no gain in fit, and its producer offers no support commitment. |

**Risk assessment.**

- **Azure OpenAI text-embedding-ada-002, version 2.** Supply chain: Hosted by the provider in KESTREL's tenant, so the exposure is a provider-side model change, caught by the pinned version and Section 3's re-test. License: The derived index is KESTREL's, with no obligation on it. Corpus attested: Nothing about the corpus. Accepted: The undisclosed corpus. KESTREL embeds only finished reports, so its own data never trains the model.

**Residual risks accepted.**

- The provider discloses nothing about the embedding model's training corpus. Owner: ML Team lead.

## Foundation model, version 1

**Covers:** foundation. **Selected:** Azure OpenAI chat completion model. **Approved:** AIRB-2028-002.

| Criterion | Azure OpenAI gpt-4o, version 2024-11-20 | An open-weight chat model, self-hosted in ML Prod |
|---|---|---|
| Publisher | Microsoft, through the Azure OpenAI catalog in Azure Government. | Various publishers on public model hubs. |
| Training data | Not disclosed by the provider. | Rarely disclosed in full. |
| Licensing | The provider's product terms, under which KESTREL's prompts and responses are not used for training. | Varies, and several open-weight licenses restrict use or users. |
| Format | Not applicable, since no weights leave the provider. | Usually safetensors. |
| Support | The provider publishes a retirement date for each model version, and AISP Section 3 re-tests before a use case moves. | Varies by publisher. |
| Evidence | The provider's FedRAMP High package and IL5 authorization, which KESTREL inherits. | Usually a model card only. |
| Fit | Offered in both US Gov regions under regional Standard deployment, with tool calling for the two agents. | Would need GPU serving capacity in ML Prod that the design does not provide. |
| Shortlisted | Yes | No. Not shortlisted, since the SADD admits foundation models only from the provider's catalog inside the IL5 authorization. |

**Risk assessment.**

- **Azure OpenAI gpt-4o, version 2024-11-20.** Supply chain: A provider-side change to the model, caught by the pinned version and Section 3's re-test before any use case moves. License: No obligation on KESTREL's prompts, drafts, or code. Corpus attested: Nothing about the corpus. Accepted: The undisclosed corpus, with injection, jailbreak, and disclosure tested on KESTREL's own configuration instead.

**Residual risks accepted.**

- The provider discloses nothing about the model's training corpus. Owner: ML Team lead.
- A provider retirement can force a model change on the provider's schedule. Owner: ML Team lead.
