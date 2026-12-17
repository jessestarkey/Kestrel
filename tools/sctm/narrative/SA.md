# SA: System and Services Acquisition

## SA-1

The program manager has issued the acquisition policy as part of KESTREL's system security policy, version 1.0. The Supply Chain Risk Management Plan will hold the acquisition procedures, including the contract security requirements. The Configuration Control Board approves the procedures, and the policy and the procedures are each reviewed at least once a year.

## SA-2

Security will be planned and funded as part of each capability. The PMO ISSE turns the CCSD's controls into requirements that enter each team's backlog. The program managers hold a dedicated application security budget line, which funds closing the gaps the PMO ISSE finds.

## SA-3

KESTREL will manage development through one lifecycle with security built into each stage. Every application, AI use case, and COTS product enters through intake, is threat-modeled before it is built, and is tested and certified before it is fielded. Roles for each stage are set in the ASP and the AISP.

## SA-4

Each acquisition will state the security functions the product must provide, the evidence the supplier must deliver, and the supplier's configuration and supply chain duties. The PMO ISSE writes these requirements from the SADD, and the supply chain lead draws the contract terms from the clause library the SCRM plan sets out. Model selection records the security criteria each model and publisher was assessed against.

## SA-4(1)

KESTREL's contracts with developers and integrators require the supplier to describe the functional properties of the security controls it delivers. The clause sits in the development set of the clause library, which the supply chain lead verifies on each contract before award.

## SA-4(2)

The same contracts require design and implementation information for the security controls the supplier delivers, through a clause in the clause library's development set.

## SA-4(5)

The same contracts require delivery in a secure, documented configuration, through a clause in the clause library's development set.

## SA-4(9)

Contracts with developers and integrators require the supplier to identify, early in development, the functions, ports, protocols, and services its product uses. That information feeds KESTREL's PPSM registration and the CMP's list of permitted services.

## SA-4(10)

Contracts for any credential, token, or PIV product require products from the FIPS 201 approved products list, through the clause library's identity set. The YubiKey contract carries it today.

## SA-5

Documentation for each certified model will be generated from its validation results. The pipeline produces a model card stating the model's intended use, tested limits, known failure modes, and retraining envelope. The PMO ISSE checks it against its evidence before certification. Administrator and user documentation for other components comes from their suppliers under their contracts.

## SA-8

Security engineering principles are applied as requirements are derived. The PMO ISSE has turned the SADD's design principles, such as least privilege, deny by default, and separation of the payload vendor data, into 24 testable requirements for every application, baselined in the ASP.

## SA-8(33)

KESTREL collects and keeps only the personal information its mission needs. Incidental imagery of people is the only personal information in the collection, and training sets keep it only where a detection task requires it. The DMP sets a minimization rule for each purpose, approved by the privacy officer, and the AISP sets the privacy requirements for models.

## SA-9

External services will be held to security requirements through their contracts and authorizations. Azure Government is relied on through its IL5 authorization, which the inherited control check confirms each year. The foundation model runs as a deployment inside KESTREL's own tenant, reached only by private endpoint. Applications call no external service outside the boundary except Purview Information Protection in the Microsoft 365 DoD tenant.

## SA-9(2)

Each contract for a service run on the provider's own systems requires the provider to identify the functions, ports, protocols, and services it uses, through the clause library's service set. KESTREL registers each one in the DoD PPSM registry.

## SA-9(5)

Processing and storage will stay in United States regions inside the cloud provider's IL5 authorization. CCSD tailoring action 5 records that location as a parameter, covering the foundation model service and KESTREL's Microsoft 365 DoD tenant.

## SA-10

Changes to the pipeline itself will be controlled. Every team's pipeline extends the Platform Team's templates, and an unapproved change to a pipeline definition stops the run and alerts the Platform Team and the Security Team. Each templates release is signed at a key ceremony with an HSM key no runner can reach, and the pipeline verifies it before any job runs. Training code and its configuration are versioned and reviewed the same way.

## SA-11

Every application and model will be tested before it is fielded. GitLab DAST scans each candidate application build in stage with a test account for each role. Models are tested for jailbreaks, prompt injection, adversarial evasion, data poisoning, and out-of-distribution inputs, against thresholds the AISP sets for each assurance level.

## SA-15

KESTREL will set its development processes, standards, and tools in the ASP and the AISP. These cover the threat modeling method, the secure coding standard, the policy-as-code gates, the approved component catalogs, and the model optimization techniques. Both plans are reviewed as a whole each year.

## SA-15(3)

Contracts with developers and integrators oblige the supplier to perform a criticality analysis of the components it delivers, to the depth KESTREL specifies. The aircraft manufacturer and both payload vendors accepted the clause by modification. The supply chain lead reads the results into the yearly dependency map, which flags single sources and concentrations.

## SA-16

Contracts with developers and integrators require the supplier to train KESTREL's staff on the security functions it delivers, through a clause in the clause library's development set.

## SA-17

Each application's security architecture will follow the SADD's design, and its threat model will document how the application meets it. The PMO ISSE checks both at the design gate before building starts.

## SA-21

Contracts whose staff work on KESTREL's components require the supplier to screen those staff to the position designation KESTREL sets, through the clause library's personnel set. The performer, the aircraft manufacturer, both payload vendors, and the penetration testing provider carry it.

## SA-22

Each asset's end of support will be forecast at least 12 months ahead, so it can be replaced in time. An asset kept past its end of support needs an exception, with its compensating controls and a replacement date. The payload processing workstation is the known case, replaced by 2028-12-31, and it connects only if the AO re-dates CCSD tailoring action 3.
