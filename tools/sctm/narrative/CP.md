# CP: Contingency Planning

## CP-1

The program manager has issued the contingency planning policy as part of KESTREL's system security policy, version 1.0. The Contingency Plan holds the procedures. The Configuration Control Board approves the procedures, and the policy and the procedures are each reviewed at least once a year.

## CP-2

The Platform Team writes the Contingency Plan, with Fleet Operations writing the fleet and ground segment sections. It names the essential functions and their recovery objectives, and the roster with a backup for every role. It also sets the restoration order, the backup policy, the manual fallbacks, and the alternate site arrangements. The ISSM reviews it, and the Configuration Control Board approves it. A printed copy is kept at each site, so it can be read when the identity provider is down.

## CP-2(1)

The plan is coordinated with the related plans and parties. These are the Incident Response Plan, the parent organization's continuity of operations and occupant emergency plans, the alternate site's operator, and the CSSP. The record of that coordination is kept with the plan.

## CP-2(2)

Capacity is planned for a contingency. The alternate site holds warm standbys sized for the four-hour objective. Recovery spokes in US Gov Arizona are sized to take the one-day objective's services if the data center is lost.

## CP-2(3)

Essential functions are resumed within each system's recovery time objective of 4 hours, 24 hours, or 7 days. The program manager approves those objectives from the business impact analysis, which sets them from outages alone.

## CP-2(5)

Essential functions continue through a disruption. The fleet keeps flying from the ground control stations with local smart card sign-in, and aircraft keep their recordings until the data lake returns. Analysts work from the last delivered products, and mission planning reverts to manual if the planning agent is unavailable.

## CP-2(8)

The plan names the critical assets behind each essential function, taken from the business impact analysis. Examples are the identity provider, the PKI and HSMs, the signing path, and the ground segment's configuration.

## CP-3

Everyone with a contingency role is trained when they take the role, after a system change, and each year. That includes the operators, the restore operators, and the Tier 0 administrators.

## CP-3(1)

Training includes simulated events. Fleet drills on degraded operations have run since the fleet integrated in Phase 3.

## CP-4

The plan is tested. Each quarter the Platform Team restores a sample from every recovery objective and measures the result against it, and production traffic fails between the data center's two circuits. A failover exercise runs each year, and a system that misses its objective is raised to the AO.

## CP-4(1)

The yearly failover exercise is coordinated with the owners of related plans, including the Incident Response Plan's owner and the CSSP.

## CP-4(2)

The yearly failover exercise runs at the alternate site, proving its standbys, its circuit, and its readiness to take the workload.

## CP-6

The alternate site stores a copy of every backup, and immutable Blob storage in US Gov Arizona stores a second copy. No single site or region holds every copy.

## CP-6(1)

The alternate site is a parent organization facility in a different region from the data center, far enough away that no regional event reaches both.

## CP-6(2)

Backups are replicated to the alternate storage sites often enough to meet each system's recovery point objective.

## CP-6(3)

Events that could leave the alternate site unreachable are planned for: a regional DISN outage, the parent organization's own emergency, or a travel restriction. In each case, the one-day objective's services restore into recovery spokes in US Gov Arizona, managed from the cloud.

## CP-7

The alternate site serves as the alternate processing site, holding warm standbys for the four-hour objective, including domain controllers, an issuing certificate authority, and CyberArk. Those services run there within their 4-hour recovery time, and the one-day objective's services restore into the recovery spokes in US Gov Arizona.

## CP-7(1)

The alternate processing site is far enough from the data center that no regional event reaches both.

## CP-7(2)

The same accessibility plans that cover the alternate storage site cover processing, with US Gov Arizona as the fallback when the alternate site cannot be reached.

## CP-7(3)

The facility agreement gives KESTREL priority access to the alternate site in an area-wide emergency, and it names who may activate the site.

## CP-7(4)

The alternate site is kept ready for use. Its standbys stay warm, a second HSM holds the escrowed keys, and a copy of every backup and two privileged access workstations are staged there.

## CP-8

Each of the data center's two circuits comes from a different carrier, and the alternate site has a third. All three ride DISN, whose transport KESTREL inherits. Production traffic fails between the data center's circuits each quarter.

## CP-8(1)

Every carrier agreement carries priority restoration of service.

## CP-8(2)

No single point of failure is able to cut the data center off. Each circuit runs on its own path, through its own building entry, to a different meet-me point.

## CP-8(3)

The data center's two circuits come from different carriers, so the loss of one carrier does not take both.

## CP-8(4)

Every carrier agreement requires the carrier to keep a contingency plan of its own.

## CP-9

Backups follow three recovery objectives set from the business impact analysis. The four-hour objective is replicated continuously with a daily full backup, the one-day objective is backed up daily, and the seven-day objective daily as an incremental with a weekly full. Each objective's schedule meets its recovery point. Azure Backup protects cloud services, and Veeam protects the data center. Services that cannot be backed up directly are exported on schedule, and fleet equipment is captured with the manufacturers' tools in maintenance windows. Every resource is bound to its objective's policy when it is created. A coverage baseline names each system's mechanism and frequency, and one system, the documentation platform's shared home, has no confirmed mechanism yet.

## CP-9(1)

Backup jobs are checked for reliability and integrity. Job results reach Splunk, a failure alerts the backup operators, and a sample is test-restored each week.

## CP-9(2)

A sample from every recovery objective is restored each quarter, rotating so every four-hour system is restored at least once a year. The registry restore re-verifies every signature.

## CP-9(3)

Backups of critical information, such as the identity provider and the PKI, are stored separately from the systems they protect. They sit in locked storage at the alternate site and in the second region. HSM key backups go only to the alternate site's HSM.

## CP-9(5)

Backup copies are transferred to the alternate site and to the second IL5 region often enough to meet each system's recovery point.

## CP-9(8)

Each Veeam backup job is encrypted under its own key pair in Entrust KeyControl, which is rooted in the nShield HSMs, and its traffic is encrypted. Cloud copies use customer-managed keys in Key Vault Premium, and Azure Backup vaults do the same.

## CP-10

Systems are restored to a known state: their last backup from before the disruption, or before the compromise if an incident caused it. A restored system returns to service only after its image and configuration match their signed baselines, a compliance scan passes, and its logs reach Splunk. The restoration order is agreed in advance, by recovery tier. Each database behind a mission application or the service desk will also be brought to its latest consistent point by replaying its transaction logs onto the restored copy, then reconciled against its source records.

## CP-10(2)

Point-in-time restore recovers database transactions to within each system's recovery point.

## CP-10(4)

Services are restorable from a known-good image within set times. Every production spoke keeps the previous certified release ready to roll back to, and each model endpoint can return to its previous certified version in minutes. Rollback is rehearsed before each model is certified.
