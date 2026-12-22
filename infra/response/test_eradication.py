"""Prove the eradication worksheet scopes, orders, and gates right, and that its check
rejects broken copies of the register and the IRP. RS-3.4.1 to RS-3.4.3.

Run from the repository root: python infra/response/test_eradication.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import eradication  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


DATA = eradication.load()
INC = 'INC-2099-0042'
ws = eradication.worksheet({'incident': INC, 'systems': [{'name': 'dc-app-01', 'platform': 'windows'}, {'name': 'gcs-01', 'platform': 'ot'}],
                            'workload_identities': ['secret-rotator'], 'service_accounts': ['svc-panos-ldap'],
                            'person_accounts': ['ana.silva'], 'vector': {'kind': 'vulnerability', 'ref': 'CVE-2099-0001'}}, DATA)
creds = {r['credential']: r for r in ws['rotation']}
expect('a Windows host is hunted for its scheduled tasks and services', {'P-01', 'P-02'} <= set(ws['persistence'][0]['hunts']))
expect('a control-system device is reflashed rather than hunted', 'maintenance window' in str(ws['persistence'][1]['rebuild']))
expect("an identity's whole reach is rotated, read or not", {'dtrack-db-password', 'confluence-db-username'} <= set(creds))
expect('a directory password rotates through CyberArk', creds['svc-panos-ldap']['kind'] == 'cpm')
expect('a person account has its card binding reissued', creds['ana.silva']['kind'] == 'cac-binding')
expect('consumers rotate before vault access', creds['dtrack-db-password']['stage'] < creds['svc-panos-ldap']['stage'])
expect('the worksheet is ordered by stage', [r['stage'] for r in ws['rotation']] == sorted(r['stage'] for r in ws['rotation']))
expect('a workload identity notes its tokens lapse rather than rotate', ws.get('native'))
expect('closure is verified by rescan, not by change record', 'rescan' in ws['closure']['verify'])
t0 = eradication.worksheet({'incident': INC, 'tier0': True, 'vector': {'kind': 'misconfiguration'}}, DATA)
expect('a Tier 0 incident resets the krbtgt key last', t0['rotation'][-1]['credential'] == 'krbtgt')
expect('a Tier 0 incident rotates every Tier 0 service account', {'gmsa-adfs', 'svc-keyfactor'} <= {r['credential'] for r in t0['rotation']})
v = eradication.worksheet({'incident': INC, 'vaults': ['dmz'], 'vector': {'kind': 'exposed-service'}}, DATA)
expect("a vault's every secret is rotated", {'edge-tls', 'kestrel-root-ca'} <= {r['credential'] for r in v['rotation']})
expect('a key from an unknown vector is a problem', 'problems' in eradication.worksheet({'incident': INC, 'vector': {'kind': 'luck'}}, DATA))
expect('an unknown platform is rebuilt', 'problems' in eradication.worksheet({'incident': INC, 'systems': [{'name': 'x', 'platform': 'mainframe'}], 'vector': {'kind': 'vulnerability'}}, DATA))
expect('an old-form incident key is refused', 'refused' in eradication.worksheet({'incident': 'INC-42'}, DATA))
ok, missing = eradication.may_close({'persistence_hunted': True, 'rotation_verified': True}, DATA['reg'])
expect('an incident without verified closure cannot close', not ok and missing == ['closure'])
expect('an incident with all three parts may close', eradication.may_close({'persistence_hunted': True, 'rotation_verified': True, 'verified_by': 'Tomas Herrera'}, DATA['reg'])[0])

CHECK = os.path.join(HERE, 'check_eradication.py')
SRC = {'reg': os.path.join(HERE, 'eradication.yaml'), 'irp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')}
CASES = {
    'a hunt in a source Splunk lacks': ('reg', 'hunt: { source: windows-hosts, finds: "Event 4698', 'hunt: { source: windows-tasks, finds: "Event 4698'),
    'a removal by a group nobody defines': ('reg', 'remove_by: KESTREL Tier 0 Identity Administrators }\n  - { id: P-11', 'remove_by: KESTREL Identity Cleaners }\n  - { id: P-11'),
    'no hunt for consent grants': ('reg', 'what: OAuth consent grants,', 'what: OAuth grants,'),
    'a platform no class covers': ('reg', 'platforms: [serverless]', 'platforms: [functions]'),
    'a reflash outside a maintenance window': ('reg', "  ot: A vendor-supported reflash of the device's signed firmware, in a maintenance window or after landing", "  ot: A vendor-supported reflash of the device's signed firmware, at once"),
    'a mechanism whose file is gone': ('reg', 'file: infra/ansible/rotate-krbtgt.yml', 'file: infra/ansible/reset-krbtgt.yml'),
    'krbtgt reset before vault access': ('reg', "    - { id: 3, name: vault access, kinds: [certificate, cpm, gmsa, cac-binding] }\n    - { id: 4, name: directory root, kinds: [krbtgt] }", "    - { id: 3, name: vault access, kinds: [certificate, cpm, gmsa, cac-binding, krbtgt] }\n    - { id: 4, name: directory root, kinds: [] }"),
    'a secrets register method with no mechanism': ('reg', '    rotator: { file: infra/identity/rotate_secrets.py,', '    spinner: { file: infra/identity/rotate_secrets.py,'),
    'a verification detection that does not exist': ('reg', 'verification_detection: Non-person entity presents a rotated or invalid credential', 'verification_detection: Stale credential'),
    'closure verified by the change record': ('reg', 'verify: An authenticated rescan of every instance shows the vulnerability absent', 'verify: The change record is closed'),
    'a missing fix with no compensating control': ('reg', '  no_fix: Record the compensating control on the incident record', '  no_fix: Record it on the incident record'),
    'a gate missing closure': ('reg', 'close_gate: [persistence, rotation, closure]', 'close_gate: [persistence, rotation]'),
    'a record closed before rotation was verified': ('reg', 'records: []', 'records:\n  - { incident: INC-2099-0042, persistence_hunted: true, verified_by: Tomas Herrera, closed: true }'),
    'an IRP that lets an incident close early': ('irp', 'an incident cannot close until all three', 'an incident should not close until all three'),
}
tmp = tempfile.mkdtemp()
try:
    paths = {k: os.path.join(tmp, os.path.basename(v)) for k, v in SRC.items()}

    def reset():
        for k, v in SRC.items():
            open(paths[k], 'w', encoding='utf-8', newline='').write(open(v, encoding='utf-8', newline='').read().replace('\r\n', '\n'))

    def check():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['irp']], capture_output=True, text=True)

    reset()
    r = check()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout + r.stderr)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        expect(f'check rejects {name}', check().returncode != 0)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'Eradication worksheet right, and {len(CASES)} broken copies rejected')
