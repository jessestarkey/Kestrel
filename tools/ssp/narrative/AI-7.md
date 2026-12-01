Models will keep learning from mission data, so the retraining path needs the same care as the first training run. Its images, cluster, and platform components are scanned and patched on the VPMP's schedule, even when no model change is pending.

Every retraining record is tied to an authenticated source. Analyst corrections are bound to the analyst's identity and the session they correct. When the fleet integrates, federated updates are authenticated by each aircraft's device certificate. IL6 releases are treated as untrusted input and pass the same checks as everything else.

Those checks are made on every record. Great Expectations validates each retraining record's schema, ranges, and labels, and checks each submitter's correction rate for floods. Federated updates arrive from the aircraft in batches over F3 and F18. Flower's robust aggregation strategies combine them as replayed rounds, so no single aircraft can dominate the result.

Candidate models are then evaluated in a disposable environment in ML Dev/Test, with no route to any production spoke beyond the shared services in F25. The held-out evaluation data is readable only by the evaluation pipeline, so a model cannot be tuned against its own test. Only then can a candidate go to Certification to Field.

However, these checks have limits of their own. Robust aggregation keeps one aircraft from dominating a round, but several compromised aircraft acting together could still shift it. Record validation catches malformed corrections and floods, not a plausible correction that is wrong. The evaluation step and Certification to Field test each retrained model for both effects before it is fielded.
