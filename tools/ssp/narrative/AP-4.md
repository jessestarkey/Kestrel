Certification to Field is the gate every release will pass before production, starting with the first platform services in Phase 1. It checks that branch protection held, that the release bundle is intact, that its approvals were valid, and that it runs to its baseline in stage. The pipeline then combines the release's findings into one risk score against the ASP's thresholds.

Branch protection comes first. Protected branches require a second reviewer, passing checks, and signed commits, with no administrator bypass, from the first commit. From Phase 1, a daily scan reports any repository that has drifted from that and opens a ticket to its owning team. The full compliance report follows in Phase 2 and becomes part of Certification to Field's evidence.

The approvals themselves are recorded where no one on the Platform Team can change them. GitLab audit event streaming forwards every review, approval, dismissal, and override to Splunk, and each batch is hashed, so any alteration is detectable. Each approval is checked against the approver's entitlement in Entra ID Governance at the time, and a merge whose approver is also its author is refused.

When a release bundle is assembled, the digest of every member is recorded. Each digest is checked again at deployment to a production spoke or an on-premises target. A bundle that fails the check is stopped and reported to the Security Team. The check extends to staging for the IL6 transfer in Phase 3. It is proven at a spare station in Phase 2 and runs at every station once the fleet integrates.

Each release also carries a versioned runtime baseline covering its workload identity, privileges, filesystem, resource limits, and exposed interfaces. Stage runs the release against that baseline before Certification to Field, with Gatekeeper and Conftest checking it. A release that would run differently in production is therefore caught before it gets there.

The baseline itself now exists, approved as version 1.0, with each of its 17 settings stated as a required value. Admission already refuses a pod that breaks the six image, privilege, filesystem, or resource settings. The other eleven, such as response headers, cookies, allowed origins, and debug features, are checked in stage only from Phase 2. Until then the owning team confirms them at Certification to Field, so they rest on that team's review rather than an automated check.

With those checks done, the pipeline scores the release. A release within the ASP's thresholds proceeds on the pipeline's evidence. A release outside them goes to the PMO ISSE, who approves it, sends it back, or routes it to the risk acceptance process. Releases are CCSD row 10, signed releases and baselines, so any residual risk above Very Low goes to the AO.

A deployment to any release target will also fail unless its application is registered in Jira Service Management Assets. Each record names the owning team, product owner, data handled, and version. Registration happens at intake, and the pipeline updates the version with each release.

Release itself is cautious. Every production spoke keeps the previous certified release ready to roll back to. A new release reaches a small share of traffic first and widens only if security and health signals stay clean. Feature flags are GitLab configuration, so changing one is a reviewed change like any other.
