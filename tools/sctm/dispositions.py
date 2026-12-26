"""Curated SCTM dispositions for KESTREL.

The build computes most of each row from the CCSD and the SADD. This file holds what only a
person can decide: which provider covers part of a control, which selected controls do not
apply, and which unclaimed controls an outcome already meets.
"""

# Providers KESTREL inherits from, each validated under Inherited Control Validation (GV-5.12).
PROVIDERS = {
    'azure': ('Azure Government', 'its IL5 provisional authorization, in both US Gov regions'),
    'disa': ('DISA', 'the Boundary Cloud Access Point, the internet access points, and DISN'),
    'pki': ('DoD PKI', 'CAC issuance and the DoD certificate authorities'),
    'cssp': ('the CSSP', 'its service agreement'),
    'cds': ('the cross domain service provider', 'the enterprise cross domain solution and its accreditation'),
    'parent': ('the parent organization', 'its enterprise security program, including the PSO and the alternate site facility'),
    'dod': ('DoD enterprise services', 'DoD issuances and JKO training'),
    'privacy': ('the DoD component privacy office', 'the component privacy program and its DoD-wide SORNs'),
}

# Provider portions. A key is a control ID or a two-letter family. A claimed control with a
# provider portion is Hybrid, and an unclaimed one is Inherited.
INHERITED = {
    'PE': (['azure', 'parent'], 'Physical protection of the cloud regions by Azure Government, and of the data center, the alternate site, and the operating sites under the PSO'),
    'PS': (['parent'], 'Personnel security under the PSO'),
    'PM-3': (['parent'], 'Security and privacy resourcing at the enterprise level'),
    'PM-8': (['dod'], 'Critical infrastructure planning at the department level'),
    'PM-13': (['dod'], 'The DoD cyber workforce program under DoDM 8140.03'),
    'PM-20': (['privacy'], 'Privacy program information published by the component'),
    'PM-20(1)': (['privacy'], 'Privacy policies on the component websites'),
    'PM-21': (['privacy'], 'Accounting of disclosures under the component privacy program'),
    'PM-24': (['privacy'], 'The component Data Integrity Board'),
    'PM-25': (['privacy'], 'Component policy minimizing PII in testing, training, and research'),
    'PM-26': (['privacy'], 'Complaint management under the component privacy program'),
    'PM-27': (['privacy'], 'Privacy reporting by the component'),
    'PT-4': (['privacy'], 'Consent mechanisms under the component privacy program'),
    'PT-6': (['privacy'], 'The DoD-wide SORNs covering user and service desk records'),
    'PT-6(1)': (['privacy'], 'Routine use review of the DoD-wide SORNs'),
    'PT-6(2)': (['privacy'], 'Exemption rules of the DoD-wide SORNs'),
    'IR-2(3)': (['privacy'], 'Breach response training under the component privacy program'),
    'IA-12(4)': (['pki'], 'In-person identity evidence validation at CAC issuance'),
    'AT-2': (['dod'], 'DoD cyber awareness and CUI training content on JKO'),
    'AT-3': (['dod'], 'DoD role-based training content on JKO'),
    'IA-5(2)': (['pki'], 'The DoD and External Certificate Authority trust anchors'),
    'SC-17': (['pki'], 'DoD PKI server certificates for user-facing edge services'),
    'SC-5': (['disa'], 'Network-layer flood absorption at the internet access points and the Boundary Cloud Access Point'),
    'SC-7': (['disa'], 'Boundary protection at the Boundary Cloud Access Point'),
    'SC-7(4)': (['disa'], 'Managed external telecommunications through the Boundary Cloud Access Point'),
    'CP-8': (['disa'], 'DISN transport for the circuits, with priority restoration'),
    'IR-4': (['cssp'], 'Around-the-clock triage and pre-approved containment'),
    'IR-6': (['cssp'], 'Reporting to the DoD reporting chain under CJCSM 6510.01B'),
    'SI-4': (['cssp'], 'Around-the-clock monitoring of forwarded telemetry'),
    'AU-6': (['cssp'], 'Review and analysis of forwarded telemetry'),
    'IR-7': (['cssp'], 'Incident response advice and assistance under the KESTREL annex of the service agreement'),
    'AC-4(8)': (['cds'], 'Guard filtering by the cross domain solution'),
    'AC-4(12)': (['cds'], 'Data type identifiers enforced by the cross domain solution'),
    'AC-4(15)': (['cds'], 'Detection of unsanctioned information by the guard'),
    'AC-4(17)': (['cds'], 'Domain authentication by the cross domain solution'),
    'AC-4(26)': (['cds'], 'Audit of filtering actions by the cross domain solution'),
    'AC-4(31)': (['cds'], 'Failed content transfer handling by the guard'),
    'MA-2': (['azure'], 'Maintenance of the cloud hardware'),
    'MA-4': (['azure'], 'Nonlocal maintenance of the cloud hardware'),
    'MA-5': (['azure'], 'Maintenance personnel for the cloud hardware'),
    'MA-6': (['azure'], 'Timely maintenance of the cloud hardware'),
    'MP-6': (['azure'], 'Sanitization of cloud storage media'),
    'SC-4': (['azure'], 'Isolation of shared hardware through the Azure Dedicated Hosts IL5 requires in the US Gov regions'),
}

# Selected controls that do not apply to KESTREL, with the reason.
NOT_APPLICABLE = {
    'AC-18(4)': 'KESTREL has no wireless LAN, and users cannot configure the datalinks.',
    'AC-19': 'KESTREL has no mobile devices, and its workstations never travel.',
    'AC-19(5)': 'KESTREL has no mobile devices, and its workstations never travel.',
    'MP-6(3)': 'Portable storage never connects to KESTREL. Government media is read at the standalone intake station, where wiping it would destroy the collection it carries.',
    'PT-7(1)': 'KESTREL collects no Social Security numbers. Accounts key on the CAC DoD ID number.',
    'PT-8': 'KESTREL runs no computer matching program.',
}

# Unclaimed controls an outcome already meets. Each is a gap only in the SADD's mapping, and
# goes to the SADD's gap register for a claim.
MET_UNCLAIMED = {}

# Controls whose only owners are narrow outcomes. The SADD's gap register asks the SCTM not to
# read them as system-wide, so each row carries this note until a system-wide owner is named.
NARROW = {'CM-6(2)', 'SA-5', 'MP-8', 'SI-19(3)'}

# Controls the program holds through an outcome its SADD mapping does not yet list for
# them, keyed by control: (outcome, the activities whose records are its evidence, why).
# The SADD is approved and is not amended, so the SCTM and the SSP name the owner, and
# the SADD's gap register takes the claim at its next revision. SAR-2030-007 and
# SAR-2030-011.
HELD_BY = {
    'AC-18(1)': ('NE-2.8', ['NE-2.8.1', 'NE-2.8.2'],
                 "The datalinks are KESTREL's only wireless, and NE-1.8's design intent names TT&C link security as what authenticates and encrypts them. Wireless Network Authentication, its claimed carrier, does not apply, since KESTREL has no wireless LAN."),
    'CM-6(2)': ('CO-1.2', ['CO-1.2.2', 'CO-1.2.3'],
                'Automated Technical Control Compliance Monitoring scans every surface against its baseline, alerts the owner on each unauthorized change, and tracks each finding to closure under the VPMP, so it is the system-wide response. The narrow outcomes keep their automated responses for their own assets.'),
    'SA-5': ('DI-6.1', ['DI-6.1.1'],
             'The CMP makes the governing plans and runbooks a configuration item class, with Confluence as the authoritative copy, so every component has its administrator and user documentation held under configuration control. The model card outcomes keep the documentation for each certified model.'),
}
