## Design Intent
One backup policy per recovery objective sets schedule, retention, and immutability, and the pipeline binds it to each resource from its recovery-objective tag. A resource without that tag cannot be deployed, so no resource is created without backup.

## External Dependencies
None outside the boundary.
