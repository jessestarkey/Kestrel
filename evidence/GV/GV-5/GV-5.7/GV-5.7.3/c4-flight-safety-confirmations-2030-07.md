# Condition C4: The Flight Safety and Keys Tier's Live Confirmations, July 2030

> **Notional system.** KESTREL is fictional. This record shows what a program's live confirmations of board conditions hold. The confirmations were made on systems that do not exist here, so each result is Notional.

| Field | Value |
|---|---|
| Items | POAM-2030-005 milestone 1, condition C4 of IATT-2028-EXT2, and item 3 of the addendum the decision on ATO-2029 sets |
| Performed | 2030-07-08 to 2030-07-26, on the demo clock |
| Performed by | Each condition's owning team, in the order the open board conditions register ranks them |
| Booked by | The Security Team, which booked each window |
| Reviewed by | Ruth Castellanos, chief engineer, as board chair, with Marcus Oyelaran, ISSM |
| Recorded by the board | CCB-2027-209, on 2030-07-29 |

## What Was Asked

POAM-2030-005 asks for a live confirmation of each open condition on a flight safety and keys component by 2030-07-31. Item 3 of the addendum asks for each of the 26 closed, or each component named for exclusion from production until it closes.

## The 26 Conditions

| No. | From | Condition | Owner | Confirmed | Result |
|---|---|---|---|---|---|
| 1 | CCB-2027-104 | Confirm the release gate's GitLab API reads with the guard token, the records officer's mission-data schedule, and the media label forms | Platform Team, with the Data Team and Fleet Operations | 2030-07-08 | Confirmed on the live system as the condition states |
| 2 | CCB-2027-117 | Confirm the ledger bucket's lock and the HSM signing on the ingest hosts | Data Team, with the Platform Team | 2030-07-09 | Confirmed on the live system as the condition states |
| 3 | CCB-2027-120 | Confirm the drift scan credentials and a clean no-op plan, endpoint resolution from key_import, Bot Manager 1.1 and WVD export in Azure Government, and the storage shared key policy alias | Platform Team | 2030-07-10 | Confirmed on the live system as the condition states |
| 4 | CCB-2027-120 | Confirm the mission teams enforce the new app roles, and reconcile the spare station bench range and site DNS zones with the ground segment zone model | Platform Team, with Fleet Operations | 2030-07-11 | Confirmed on the live system as the condition states |
| 5 | CCB-2027-121 | Confirm the enrichment account, the stage probe token, the package API, and the monthly report schedule, and hold the first template signing ceremony | Platform Team | 2030-07-12 | Confirmed on the live system as the condition states |
| 6 | CCB-2027-126 | Confirm aircraft station enrollment and renewal under the new certificate profile | Fleet Operations | 2030-07-15 | Confirmed on the live system as the condition states |
| 7 | CCB-2027-130 | Send the bucket policy log to Splunk, register the key import host's Azure sign-in, and review the IaC suppressions due 2028-09-30 | Platform Team | 2030-07-16 | Built, then confirmed on the live system as the condition states |
| 8 | CCB-2027-131 | Confirm the release runner's reader roles and cluster access, the lineage attestations, the Curation entitlement and policy, and the registry properties | Platform Team | 2030-07-17 | Confirmed on the live system as the condition states |
| 9 | CCB-2027-132 | Approve the Azure ML service tag egress rules, build the workspace and cluster in OpenTofu, and add the model registry repository | Platform Team, with the ML Team | 2030-07-18 | Built, then confirmed on the live system as the condition states |
| 10 | CCB-2027-132 | Confirm ModelScan in the intake image, the first signed model, the serving admission job, and the traffic fields the egress detections read | ML Team, with the Security Team | 2030-07-19 | Confirmed on the live system as the condition states |
| 11 | CCB-2027-134 | Build the model withdrawal job in the release project | ML Team | Open | Not built in July, since the ML Team spent the month on the penetration test closures. Every model stays out of operational use until its Certification to Field record exists, so the withdrawal job is excluded from production until it is built |
| 12 | CCB-2027-139 | Confirm the fleet HSM counter-signature and import the key pins at the spare station and spare aircraft | Fleet Operations | 2030-07-22 | Confirmed on the live system as the condition states |
| 13 | CCB-2027-147 | Confirm the release runner reads every spoke NSG and the production network policies, data center services present Keyfactor certificates, and a plaintext call into the mesh is refused | Platform Team | 2030-07-23 | Confirmed on the live system as the condition states |
| 14 | CCB-2027-152 | Hold the zone key ceremony and confirm TPM sealing on the pipeline hosts | Data Team, with the Platform Team | 2030-07-24 | Built, then confirmed on the live system as the condition states |
| 15 | CCB-2027-154 | Run bench cases DL-01 to DL-10 and confirm the link health fields and the operations watch queue | Fleet Operations | 2030-07-25 | Confirmed on the live system as the condition states |
| 16 | CCB-2027-154 | Confirm the custom App-ID signatures, Content-ID forwarding, the Guardian decoders, and the SPAN capture port | Fleet Operations, with the Platform Team | 2030-07-26 | Confirmed on the live system as the condition states |
| 17 | CCB-2027-157 | Record the bench RF survey and running firmware, and test TEE attestation and zeroization on the spare aircraft | Fleet Operations, with the ML Team | Open | The bench RF survey and the running firmware are recorded, but the spare aircraft was not released for a TEE and zeroization test in July. The spare aircraft is excluded from production until the test passes |
| 18 | CCB-2027-157 | Confirm no Wi-Fi or Bluetooth adapter is enabled on workstations or stations | IT Operations | 2030-07-26 | Confirmed on the live system as the condition states |
| 19 | CCB-2027-174 | Confirm station sign-in records name the account and the source address | Fleet Operations | 2030-07-26 | Confirmed on the live system as the condition states |
| 20 | CCB-2027-175 | Sign the fleet restoration agreement, file the first bench spare captures and restores, and confirm the station detection off switch | Fleet Operations | Open | The bench spare captures and restores are filed, and the station detection off switch is confirmed. The fleet restoration agreement waits on the aircraft manufacturer, who has not signed, so fleet restoration is excluded from production until it does |
| 21 | CCB-2027-176 | Record the Artifactory filestore key, and confirm the DMZ staging volumes and the tool executor limits | Platform Team | 2030-07-26 | Confirmed on the live system as the condition states |
| 22 | CCB-2027-183 | Confirm the Threat Prevention subscription on the ground firewalls and the CyberArk live session filter | Platform Team | 2030-07-17 | One ground firewall showed a lapsed Threat Prevention subscription. The Platform Team renewed it on 2030-07-15, and all four then confirmed, with the CyberArk live session filter |
| 23 | CCB-2027-184 | Confirm each site sensor learns per zone and the ground firewalls log every conduit session | Fleet Operations, with the Security Team | 2030-07-26 | Confirmed on the live system as the condition states |
| 24 | CCB-2027-184 | Run bench cases PNT-01 to PNT-05 before a site flies under PNT monitoring | Fleet Operations, with the Security Team | 2030-07-26 | Confirmed on the live system as the condition states |
| 25 | CCB-2027-185 | Confirm ModelScan scans ONNX artifacts, and the findings HEC token accepts the kestrel:app sourcetype | ML Team, with the Security Team | 2030-07-26 | Confirmed on the live system as the condition states |
| 26 | CCB-2027-185 | Confirm ONNX Runtime static quantization runs on the onboard runtime | ML Team | Open | Not run in July. The onboard detection model stays out of operational use until its Certification to Field record exists, so the onboard runtime is excluded from production until quantization is confirmed |

## Result

Twenty-two conditions are confirmed and closed in CCB-2027-209. Four stay open, and each component they name is excluded from production until its condition closes. Those four are the model withdrawal job, the spare aircraft, fleet restoration, and the onboard runtime.

No component carried test traffic with its condition open during the month. The four open conditions stay under POAM-2030-005, whose second milestone closes them or records a design change by 2030-10-31.

Two of the four rest on AI work. No AI use case enters operational use before its Certification to Field record exists, so those exclusions change no planned use. Fleet restoration waits on the aircraft manufacturer's signature, which only the manufacturer can give.

The confirmations rest on the owning teams' records of each window. The SCA has not examined them, and its RAR reissue under C11 judges what they show.
