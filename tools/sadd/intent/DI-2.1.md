## Design Intent
Every cloud resource is created from code, using the Platform Team's landing zone modules, which set secure defaults. Policy-as-code checks in the pipeline and in Azure Policy block a resource that departs from them. A second reviewer approves each change, and a second approver approves its plan before the pipeline applies it. A root that grants privileged access or sets policy is applied by a Tier 0 administrator from a privileged access workstation instead, under the same review. Azure Policy cannot tell a portal change from a pipeline change. So a change a person makes outside code is detected from the activity log, then added to code or reversed. Every on-premises server is built from the same kind of templates through the configuration automation platform.

## External Dependencies
None outside the boundary.
