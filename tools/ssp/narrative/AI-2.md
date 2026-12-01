A model is only as trustworthy as the data it learns from. This capability screens every training batch for poisoning, checks labels for integrity, strips personal information from training records, and keeps every dataset as an immutable, traceable snapshot.

Before the ATO, training will use government-furnished prior collection that the AO admits under the interim authorization, received over F28, plus synthetic and simulator data. KESTREL's own collection, analyst corrections, federated updates, and IL6 releases join after the ATO. From Phase 2, Great Expectations and cleanlab screen every batch for anomalies and suspect labels before it enters the ML training zone.

Labels are guarded as closely as the data. From Phase 2, they come only from the Data Team's cleared annotators, analyst corrections, and model corrections released from the IL6 enclave. Each mission team's zone has its own CVAT instance, so the payload vendor split holds. A sample of every batch is labeled twice to catch disagreement, and each correction is bound to the analyst or IL6 release record behind it.

Personal information is removed before training. From Phase 2, Presidio removes personal fields from training records. People in imagery need more care. The ML Team builds a person-detection model in Phase 2, certifies it in Phase 3, and delivers it to each zone. Until then, a Data Team reviewer blurs or crops people by hand before frames enter the training zone. Each record's provenance notes the technique applied.

Finally, from Phase 2, every training run will read an immutable lakeFS snapshot on StorageGRID in the ML training zone, identified by its content hash. Each snapshot's provenance names its source zones, its release approvals, and its payload vendor terms. Any model can therefore be traced back to its exact data and the permissions that came with it.

Screening has a known limit. It finds statistical anomalies and labels that disagree, so a poisoned sample built to look like ordinary data can pass it. The poisoning tests in validation measure how much the screens catch, and the snapshot provenance lets a model trained on a poisoned batch be traced and retrained without it.
