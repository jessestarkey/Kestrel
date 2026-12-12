## Design Intent
Systems on the `4h` objective have a recovery time of 4 hours and a recovery point of 15 minutes. Systems on the `24h` objective have 24 hours for both. Systems on the `7d` objective have a recovery time of 7 days and a recovery point of 24 hours. Each system's objective follows from how long an outage of the processes it serves can last, never from its mission criticality. Raw collection has an extra safety net, since aircraft storage modules keep each recording until the backup holding it completes. The objectives come from the business impact analysis (`RK-3.2`), and the program manager approves them. Provisional objectives cover the Phase 1 services until that analysis confirms them. Every recovery test is checked against them, and any system that misses is raised to the AO.

## External Dependencies
None outside the boundary.
