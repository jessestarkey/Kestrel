"""Check the Tier 0 hardening register. ID-1.5.1 to ID-1.5.4.

The rules:
  (1) The domain controllers require LDAP signing and channel binding, a strong
      certificate mapping, NTLMv2 only, and AES-only Kerberos. Only domain controllers
      hold unconstrained delegation, any constrained delegation cites an SIA, AdminSDHolder
      has no additions, no ordinary user joins computers, and trusts must filter SIDs.
  (2) The root authority is offline, the issuing authorities refuse requester-supplied
      names and unencrypted requests, web enrollment is absent, no broad group manages an
      authority, there are no enrollment agents, and the adcs_authority role sets the same.
  (3) Every template has an entry, and only the templates the profiles build. A template
      whose requester supplies an authenticating subject is enrolled only by an issuance
      service or needs approval, and no broad group enrolls in one or owns any template.
  (4) One sync server is active at the data center and one stages at the alternate site,
      both in the inventory and in the Tier 0 silo's servers OU. The connector never gets
      password hash or writeback rights, the Entra connector is an application, and the
      Entra root blocks soft and hard match takeover.
  (5) krbtgt is reset twice, at least ten hours apart, every 180 days. LAPS keeps a 30-day
      encrypted password and leaves restore mode to break-glass. Each service account is a
      group Managed Service Account within 30 days, or vaulted within 90 in a safe that
      exists, and AMP Section 3 states the same cadences.
  (6) The playbooks and detections the register relies on exist.

Run from the repository root: python infra/identity/check_tier0.py [tier0.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
load = lambda *p: yaml.safe_load(read(*p))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'tier0.yaml'), encoding='utf-8'))
pki = load('infra', 'crypto', 'pki', 'certificate-profiles.yaml')
priv = load('infra', 'identity', 'privileged.yaml')
inv = load('infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml')
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
errors = []

# (1)
d = reg['directory']
values = {r['name']: r['data'] for r in d['registry']}
for name, want in {'LDAPServerIntegrity': 2, 'LdapEnforceChannelBinding': 2, 'StrongCertificateBindingEnforcement': 2,
                   'LmCompatibilityLevel': 5, 'SupportedEncryptionTypes': 2147483640}.items():
    if values.get(name) != want:
        errors.append(f'directory: {name} must be {want}, is {values.get(name)}')
if 'Spooler' not in d['disabled_services']:
    errors.append('directory: the print spooler must be disabled on domain controllers')
if d['unconstrained_delegation'] != ['domain controllers']:
    errors.append('directory: only domain controllers may hold unconstrained delegation')
for c in d['constrained_delegation']:
    if not str(c.get('sia', '')).startswith('SIA-'):
        errors.append(f"directory: constrained delegation for {c.get('account')} cites no SIA")
if d['adminsdholder_extra_principals']:
    errors.append('directory: AdminSDHolder must carry no principal beyond the built-in ones')
if d['machine_account_quota'] != 0:
    errors.append('directory: ordinary users must not join computers')
if d['trust_rule'] != 'sid_filtering' or any(not t.get('sid_filtering') for t in d['trusts']):
    errors.append('directory: every trust must filter SIDs')

# (2)
ca = reg['certificate_authorities']
root = next((a for a in pki['authorities'] if a['id'] == ca['root_offline']), None)
if not root or root['kind'] != 'root' or root['online']:
    errors.append('certificate authorities: the named root must be the offline root in certificate-profiles.yaml')
if 'EDITF_ATTRIBUTESUBJECTALTNAME2' not in ca['edit_flags_removed']:
    errors.append('certificate authorities: requests must not add their own alternative names (ESC6)')
if 'IF_ENFORCEENCRYPTICERTREQUEST' not in ca['interface_flags_set']:
    errors.append('certificate authorities: requests must be encrypted (ESC11)')
if 'ADCS-Web-Enrollment' not in ca['absent_features']:
    errors.append('certificate authorities: web enrollment must be absent (ESC8)')
if ca['enrollment_agents']:
    errors.append('certificate authorities: there must be no enrollment agents (ESC3)')
broad = set(reg['unprivileged_groups'])
if broad & set(ca['ca_managers'] + ca['certificate_managers']):
    errors.append('certificate authorities: a broad group may manage an authority (ESC7)')
role = load('infra', 'ansible', 'roles', 'adcs_authority', 'defaults', 'main.yml')
for key, mine in (('edit_flags_removed', 'adcs_authority_edit_flags_removed'), ('interface_flags_set', 'adcs_authority_interface_flags_set'),
                  ('absent_features', 'adcs_authority_absent_features')):
    if role.get(mine) != ca[key]:
        errors.append(f'certificate authorities: the adcs_authority role does not set the register\'s {key}')
if set(role.get('adcs_authority_unprivileged_groups', [])) != broad:
    errors.append('certificate authorities: the adcs_authority role checks a different list of broad groups')

# (3)
built = {p['template']['name']: p for p in pki['profiles'] if 'template' in p}
if set(built) != set(reg['templates']):
    errors.append(f"templates: the register covers {sorted(reg['templates'])}, the profiles build {sorted(built)}")
for name, t in reg['templates'].items():
    prof = built.get(name, {})
    authn = {'client_auth', 'smartcard_logon'} & set(prof.get('eku', []))
    if t['subject'] == 'request':
        if authn and not (set(t['enroll']) <= set(reg['issuance_services']) or t.get('manager_approval')):
            errors.append(f'templates: {name} lets a requester name an authenticating subject (ESC1)')
        if set(t['enroll']) & broad:
            errors.append(f'templates: a broad group enrolls in {name}, whose requester supplies the subject')
    elif t['subject'] != 'directory':
        errors.append(f"templates: {name} has subject {t['subject']!r}, not request or directory")
    if 'request_agent' in prof.get('eku', []):
        errors.append(f'templates: {name} carries the Certificate Request Agent usage (ESC3)')
if set(reg['template_owners']) & broad:
    errors.append('templates: a broad group owns the templates (ESC4)')

# (4)
s = reg['synchronization']
modes = {h: v['mode'] for h, v in s['servers'].items()}
if sorted(h for h, m in modes.items() if m == 'active') != [h for h in modes if h.startswith('dc-')] or \
        not any(m == 'staging' and h.startswith('alt-') for h, m in modes.items()) or len([m for m in modes.values() if m == 'active']) != 1:
    errors.append('synchronization: one active server at the data center and a staging server at the alternate site are required')
if sorted(inv.get('directory_sync_servers', {}).get('hosts', {}) or {}) != sorted(modes):
    errors.append('synchronization: the inventory group directory_sync_servers must hold exactly the register\'s servers')
silo_ous = [ou for silo in priv['silos'] if silo['name'] == 'KESTREL-Tier0' for ou in silo['computers_ous']]
if s['ou'] not in silo_ous:
    errors.append('synchronization: the servers must sit in an OU the Tier 0 silo holds')
if 'Entra Connect' not in priv['tier_model']['tier0']['systems']:
    errors.append('synchronization: the tier model must place Entra Connect in Tier 0')
if set(s['connector_permissions']) & set(s['refused_permissions']) or 'Set-ADSyncPasswordHashSyncPermissions' not in s['refused_permissions']:
    errors.append('synchronization: the connector must never get password hash or writeback permissions')
if s['entra_authentication'] != 'application':
    errors.append('synchronization: the Entra connector must authenticate as an application')
if not (s['block_soft_match'] and s['block_hard_match_takeover']):
    errors.append('synchronization: soft match and hard match takeover must both be blocked')
tenant = read('infra', 'identity', 'entra', 'tenant.tf')
if 'blockSoftMatchEnabled' not in tenant or 'blockCloudObjectTakeoverThroughHardMatchEnabled' not in tenant:
    errors.append('synchronization: the Entra root does not set the synchronization features')

# (5)
r = reg['rotation']
k = r['krbtgt']
if k['every_days'] > 180 or k['resets'] != 2 or k['wait_hours'] < 10:
    errors.append('rotation: krbtgt must be reset twice, at least ten hours apart, at least every 180 days')
l = r['laps']
if l['backup_directory'] != 2 or l['password_age_days'] > 30 or l['password_length'] < 15 or not l['encryption'] or l['backup_dsrm']:
    errors.append('rotation: LAPS must keep an encrypted password of 15 or more characters for at most 30 days, outside restore mode')
if l['post_authentication_actions'] not in (1, 3, 5, 11):
    errors.append('rotation: LAPS must reset the password after it is used')
safes = {x['name'] for x in priv['cyberark']['safes']}
for a in r['service_accounts']:
    if a['kind'] == 'gmsa' and a['every_days'] > 30:
        errors.append(f"rotation: {a['account']} is a group Managed Service Account, so it rotates within 30 days")
    elif a['kind'] == 'cyberark' and (a['every_days'] > 90 or a.get('safe') not in safes):
        errors.append(f"rotation: {a['account']} must sit in an existing CyberArk safe and rotate within 90 days")
    elif a['kind'] not in ('gmsa', 'cyberark', 'automatic', 'machine'):
        errors.append(f"rotation: {a['account']} has an unknown kind {a['kind']!r}")
sec3 = amp.split('## 3. ')[1].split('\n## ')[0] if '## 3. ' in amp else ''
for needle, why in ((f"Every {k['every_days']} days, twice in succession", 'the krbtgt cadence'),
                    (f"Every {l['password_age_days']} days, by Windows LAPS", 'the LAPS cadence'),
                    ('Entra Connect Sync', 'the sync service accounts')):
    if needle not in sec3:
        errors.append(f'AMP Section 3 does not state {why}: {needle!r}')

# (6)
for f in ('harden-directory.yml', 'rotate-krbtgt.yml', 'configure-adcs-authority.yml', 'adcs-templates.yml'):
    if not os.path.isfile(os.path.join(ROOT, 'infra', 'ansible', f)):
        errors.append(f'playbook {f} does not exist')
det = read('infra', 'splunk', 'detections', 'identity-tier0.yaml')
for name in ('Delegation granted to an account', 'AdminSDHolder changed', 'krbtgt password reset',
             'Certificate issued with a requester-supplied alternative name'):
    if f'name: {name}' not in det:
        errors.append(f'detection {name!r} does not exist')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Tier 0: {len(values)} directory settings, {len(reg['templates'])} templates with set enrollers, "
      f"{len(modes)} sync servers, krbtgt every {k['every_days']} days, LAPS every {l['password_age_days']}, "
      f"and {len(r['service_accounts'])} service accounts on a cadence")
