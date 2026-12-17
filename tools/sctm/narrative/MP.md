# MP: Media Protection

## MP-1

The program manager has issued the media protection policy as part of KESTREL's system security policy, version 1.0. The media protection procedures, which Fleet Operations and IT Operations write, will carry it out. The Configuration Control Board approves the procedures, and the policy and the procedures are each reviewed at least once a year.

## MP-2

The Media Protection Procedures prohibit removable media except for three classes: each aircraft's mission storage modules, encrypted government media carrying prior collection, and the datalink key loaders. Each class names its issuer, its custodian, its accountability record, and the only components that may read it. Mission storage modules can be read only at a ground control station and the IT/OT DMZ, and key loaders are held under two-person custody. A check holds the classes to the system description and the CMP's device control rule. Across the IT estate, removable storage is blocked by policy.

## MP-3

Every permitted removable medium carries a CUI label with its handling caveat and its accountability identifier, applied when it is issued or received. No removable medium is exempt from marking inside a controlled area. Drives fixed inside equipment are exempt while installed, and are labeled before they are removed.

## MP-4

Mission storage modules are kept in each station's locked store when they are not in an aircraft, and government media in the intake station's locked cabinet. Key loaders are stored in a safe that needs two key custodians to open. Removed drives and modules wait in a locked media store until they are sanitized.

## MP-5

Mission storage modules are encrypted under keys in the aircraft's crypto module, logged when they leave an aircraft and at each handoff, and carried by a named custodian in sealed, tamper-evident containers. Encrypted government media is received into the data center's controlled area and logged from receipt to return. Key loaders move only with both key custodians present.

## MP-6

Media is sanitized on site by a method set for its type and the data it held. A drive reused inside KESTREL is purged first with Blancco Drive Eraser, and every drive, station disk, and mission storage module is destroyed before it leaves KESTREL's control. Key loaders, HSMs, and datalink crypto modules are zeroized, then destroyed at the end of their life. Cloud storage media is sanitized by the provider under its authorization.

## MP-6(1)

Each sanitization is verified by a second person, who did not perform it. The performer and the verifier both sign a certificate of sanitization or destruction carrying the fields NIST SP 800-88 Rev. 2 lists, attached to the asset's decommissioning record in Jira Service Management.

## MP-6(2)

The erasure stations and the on-site shredders are tested each year. A seeded drive of each media type is purged and read back with a forensic tool, and a sample of each shredder's output is measured against its rated particle size. A failed test stops that equipment's use until it passes again.

## MP-7

Removable storage will be blocked on every workstation, desktop, and server by device control policy. The one exception is the media intake station, which reads only encrypted government media. Mission storage modules are used only in aircraft and ground control stations.
