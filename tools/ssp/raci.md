The matrix binds each governance activity to positions rather than people, so it survives a change of role holder. **R** performs the work, **A** approves it, **C** is consulted before it is done, and **I** is told once it is. Each row has one approver, and no row has the same party both performing and approving a security decision. The Governance Program Charter defines each role and what it may decide.

| Activity | AO | Program manager | PMO ISSE | ISSM | ISSOs | SCA | PSO | CCB | Team leads | Security Team | CSSP | AI/ML board | Supply chain lead |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Categorization and control selection (CCSD) | A | I | R | C |  | C |  |  |  |  |  |  |  |
| Security architecture (SADD) | A | I | R | C |  |  |  |  | C | I |  |  |  |
| Security Implementation Plan | I | A | R | C |  |  |  |  | C |  |  |  |  |
| System Security Plan and SCTM | A | I | C | R | C | I |  |  |  |  |  |  |  |
| Governing plans and charters | I |  | C | C |  |  |  | A | R |  |  |  |  |
| Changes to the rule base, identity provider, or an interconnection |  |  | C | C |  |  |  | A | R | I |  |  |  |
| Security impact analysis of a change | I |  | C | A | R |  |  |  |  |  |  |  |  |
| Release approval (Certification to Field) |  |  | A | I |  |  |  |  | R | C |  |  |  |
| Risk acceptance within the PMO ISSE's delegation | I |  | A | R |  |  |  |  |  |  |  |  |  |
| Risk acceptance above the delegation | A | C | C | R |  |  |  |  |  |  |  |  |  |
| Policy exceptions within the delegation | I |  | A | C |  |  |  |  | R |  |  |  |  |
| Control assessment | A |  | I | C |  | R |  |  |  |  |  |  |  |
| POA&M items and their closure | I |  |  | A | R |  |  |  | C |  |  |  |  |
| Continuous monitoring reporting | I |  |  | A | R |  |  |  |  |  |  |  |  |
| Incident declaration and response | I | I |  | A |  |  |  |  | C | R | C |  |  |
| Containment that cannot wait |  |  |  | A |  |  |  |  |  | I | R |  |  |
| Incident reporting up the DoD chain | I |  |  | A |  |  |  |  |  |  | R |  |  |
| Spill handling and release of held copies | C |  |  | R |  |  | A |  |  | I |  |  |  |
| Emergency changes |  |  |  | I |  |  |  | A | R | R |  |  |  |
| Break-glass account use |  | I |  | A |  |  |  |  | R | I | I |  |  |
| AI use cases and the AI Component Catalog |  |  | C | I |  |  |  |  | R |  |  | A |  |
| Supplier assessment and reassessment |  | I | A | C |  |  |  |  | I |  |  |  | R |
| Role definitions and this matrix | I | A | C | R | I | I | I | I | I | I | I | I | I |

The Security Team and the CSSP read and audit. They hold no administrative roles, apart from the exceptions Privileged Access Control (`ID-4.1`) lists, such as the detection content role that deploys rules through the pipeline. The ISSM reviews this matrix each year, and on any change of role holder, organization, contract, or boundary.
