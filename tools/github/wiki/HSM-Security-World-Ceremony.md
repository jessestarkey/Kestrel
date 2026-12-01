> **Notional system.** KESTREL is fictional. This page stands in for a runbook in KESTREL's self-hosted Confluence.

# HSM Security World Ceremony

| Field | Value |
|---|---|
| Executes | DA-3.4: HSM and Hardware Root-of-Trust Management, under the [Key Management Plan](Key-Management-Plan) |
| Owner | Platform Team (Tier 0 administrators) |
| Reviewed by | ISSM |
| Version | 1.0, approved by the ISSM on 2027-05-05 |

## Purpose

This runbook creates KESTREL's nShield security world, enrolls the HSMs into it, and generates the keys that never leave hardware. It also covers the smaller ceremonies that later change the world, such as replacing a card or generating a new key. The world's settings are declared in [`infra/crypto/hsm/security-world.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml), and a ceremony carries out that file as written. A ceremony that needs a different setting changes the file first, through a merge request and the Configuration Control Board.

## Roles

A ceremony has four roles, and no person holds two of them:

- **Ceremony lead.** A Tier 0 administrator who runs each step at the module.
- **Witness.** An ISSO who checks each step against this runbook and signs the record.
- **Card holders.** The people named in the security world file for each card set. Each receives and accepts their own card in person.
- **Recorder.** A Security Team member who writes the ceremony record as the steps happen.

## Before the ceremony

1. The change record is approved in Jira Service Management, and it names the ceremony type, the date, and every participant.
2. The ceremony takes place in the data center's Tier 0 room, with no personal electronic devices present. The room's access log records everyone who enters.
3. The witness checks each module's tamper seals and electronic serial number against Jira Service Management Assets before it is powered on.
4. The card holders bring government identification, which the witness checks against the change record.

## Creating the world

These steps run once, when the HSMs are first provisioned. The nShield utilities named here run on the remote file system host, `dc-rfs-01`.

1. **Initialize each module.** Put each module into initialization mode and confirm it reports the expected serial number with `enquiry`.
2. **Create the world.** Run `new-world` with the settings in the security world file: FIPS 140-3 Level 3 mode, audit logging on, remote administration off, and key recovery on. Write the administrator card set at its quorum, two of four, one card per named holder.
3. **Set the audit destination.** Point each module's audit logging at its client's local syslog listener, which the `hsm_audit` Ansible role configures to forward to Splunk. Confirm the first audit record arrives in Splunk's `hsm` index before continuing.
4. **Enroll the other modules.** Enroll the second data center module and the alternate site's standby into the same world, then return each to operational mode.
5. **Create the operator card sets.** Run `createocs` for each set in the file, at its quorum, writing one card per named holder. Only the issuing authorities' set is persistent.

## Generating hardware-held keys

1. **Generate in the module.** Run `generatekey` for each key, protected by the operator card set the security world file names. The key is generated inside the module and is never exported in the clear.
2. **Prove where it was made.** Run `nfkmverify` on each new key. It checks the module's key generation certificate, which shows the key was generated inside a module of this world, under the protection and access rules recorded. A key that fails verification is destroyed and generated again.
3. **Record each key.** The recorder writes each key's name, protection, card set, and the verification result into the ceremony record.

## Backing up the world

1. Synchronize the world and key files to the alternate site's remote file system host over F19 with `rfs-sync`. The files are encrypted under the world's keys and are useless outside a module of this world.
2. At the alternate site, confirm the standby module loads the world and can see each key, without using any of them.

## Closing the ceremony

1. Each card holder signs for their card, and the cards go to their holders' safes.
2. The witness confirms that Splunk holds an audit record for every module operation the ceremony performed.
3. The recorder files the ceremony record as evidence, linked from the change record, and the witness signs it.
4. The ceremony lead closes the change record.

## Later ceremonies

The same roles and the same record apply to every later change to the world:

| Change | Cards needed | Notes |
|---|---|---|
| Replace a lost or departed holder's administrator card | Administrator quorum, two of four | The lost card's set is rewritten, so the old card no longer works |
| Replace an operator card | The set's quorum | Run `createocs` again for that set |
| Generate a new row 13 key | That key's operator set, two of three | Verified with `nfkmverify` like the first keys |
| Recover an escrowed key | Administrator quorum, two of four | Needs the ISSM's and a Tier 0 administrator's approval first, under KMP Section 3 |
| Add or replace a module | Administrator quorum, two of four | The module's serial number is added to Assets before enrollment |

## Records

Every ceremony produces a ceremony record. It lists the participants, the modules and their serial numbers, and each step with its time and result. It also records each card issued and to whom, each key generated with its verification result, and the audit records that confirm it. The record is kept for the life of the world.
