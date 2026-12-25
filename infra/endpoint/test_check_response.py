"""Prove check_response.py rejects a broken endpoint response baseline.

Each case edits a parsed copy of response.yaml, the IRP page, or the sensor role's
defaults in a temporary folder outside the repository, and expects the check to fail for
its own reason. Run from the repository root: python infra/endpoint/test_check_response.py
"""
import json, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_response.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'response.yaml'), encoding='utf-8'))
IRP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
DEF = open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'defender_endpoint', 'defaults', 'main.yml'), encoding='utf-8').read()


def group(reg, name):
    return next(g for g in reg['device_groups'] if g['name'] == name)


def setg(name, **kw):
    def f(reg):
        group(reg, name).update(kw)
    return f


def role(name, **kw):
    def f(reg):
        next(r for r in reg['roles'] if r['name'] == name).update(kw)
    return f


def swap_ranks(reg):
    group(reg, 'KESTREL Tier 0')['rank'], group(reg, 'KESTREL Production')['rank'] = 2, 1
    reg['device_groups'][0], reg['device_groups'][1] = reg['device_groups'][1], reg['device_groups'][0]


CASES = {
    'Tier 0 with automated response': (setg('KESTREL Tier 0', automation='Semi - require approval for all folders'), None, None, 'runs no automated response'),
    'a playbook isolating Tier 0': (setg('KESTREL Tier 0', playbook='approval', irp_row='Isolate a production host with Defender XDR'), None, None, 'runs no automated response'),
    'Tier 0 outranked': (swap_ranks, None, None, 'must rank first'),
    'an automation level Microsoft lacks': (setg('KESTREL Production', automation='Mostly automatic'), None, None, "is not one of Microsoft's"),
    'production isolated unattended': (setg('KESTREL Production', playbook='automatic', irp_row='Isolate a host outside production with Defender XDR'), None, None, 'only the non-production group'),
    'a row the IRP lacks': (setg('KESTREL Production', irp_row='Isolate anything'), None, None, 'one the IRP lacks'),
    'the IRP row made unattended': (None, ('| Isolate a production host with Defender XDR | High | Security Team approval in the playbook |', '| Isolate a production host with Defender XDR | High | Unattended |'), None, 'needs approval under a row that runs Unattended'),
    'ungrouped devices treated as production': (setg('Ungrouped devices (default)', role='KESTREL Endpoint Responder'), None, None, 'does not reach it'),
    'the responders reaching Tier 0': (role('KESTREL Endpoint Responder', device_groups=['KESTREL Production', 'KESTREL Non-Production', 'KESTREL Tier 0']), None, None, 'reaches Tier 0'),
    'a role able to change tamper protection': (role('KESTREL Endpoint Responder', left_out=['Authorization (Manage)']), None, None, 'Core security settings'),
    'a role out of step with the identity baseline': (role('KESTREL Endpoint Responder', permissions=['Security data basics (Read)', 'Response (Manage)']), None, None, 'must match its custom role'),
    'a Tier 0 class the role does not tag': (None, None, ('  - certificate_authorities\n', ''), 'Tier 0 classes'),
    'a tag the role never sets': (setg('KESTREL Non-Production', tag='KESTREL-DEV'), None, None, 'never sets the tag KESTREL-DEV'),
    'isolation outliving the automatic release': (lambda r: r['actions']['isolate'].update(alert_after_days=8), None, None, 'automatic release'),
    'file quarantine with nothing for RHEL': (lambda r: r['actions']['file_quarantine'].pop('other_os'), None, None, 'what covers RHEL'),
    'a library script that is not in the repository': (lambda r: r['library'].append({'name': 'sweep.ps1', 'os': 'windows', 'does': 'Removes things'}), None, None, 'not in response-scripts/'),
    'a script in the repository the library omits': (lambda r: r['library'].pop(), None, None, 'not in the library'),
    'unsigned scripts allowed': (lambda r: r['settings'].update(live_response_unsigned_scripts=True), None, None, 'unsigned'),
    'a Splunk source that does not exist': (lambda r: r['xdr']['sources'][0].update(splunk_source='mde-alerts'), None, None, 'names no Splunk source'),
    'the network missing from the XDR view': (lambda r: r['xdr'].update(sources=[s for s in r['xdr']['sources'] if s['source'] != 'network']), None, None, 'XDR view must cover'),
    'the playbook identity able to quarantine files': (lambda r: r['playbook_identity']['permissions'].append('Machine.StopAndQuarantine'), None, None, 'only Machine.Read.All and Machine.Isolate'),
    'automated response approved by no known group': (lambda r: r['automated_response']['approvals'].update(by='KESTREL Approvers'), None, None, 'approved in the Action center'),
    'a queue read after the pending timeout': (lambda r: r['automated_response']['approvals'].update(review_every_days=8), None, None, 'pending timeout'),
    'attack disruption reaching Tier 0': (lambda r: r['automated_response']['attack_disruption'].update(excluded_groups=['Ungrouped devices (default)']), None, None, 'must exclude every group'),
    'attack disruption containing production': (lambda r: r['automated_response']['attack_disruption'].update(policy_applications=[]), None, None, 'turns off every device action'),
    'attack disruption able to disable break-glass': (lambda r: r['automated_response']['attack_disruption']['user_exclusions'].remove('kbg-directory'), None, None, 'break-glass account'),
    'live response under a role not named': (lambda r: r['live_response'].update(roles=['KESTREL Endpoint Responder']), None, None, 'only the roles named'),
    'live response activated without PIM': (lambda r: r['live_response'].update(activation='standing'), None, None, 'PIM for Groups'),
    'an incident pattern that drifted': (lambda r: r['live_response'].update(incident_pattern='^INC-\\d+$'), None, None, 'incident pattern'),
    'sessions kept out of the Action center': (lambda r: r['live_response'].update(recorded_in=['The command log only']), None, None, 'recorded in its command log and the Action center'),
    'sessions reconciled monthly': (lambda r: r['live_response'].update(reconcile_every_days=30), None, None, 'reconciled at least weekly'),
    'the IRP without the baseline': (None, ('[endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) (`infra/endpoint/response.yaml`)', 'endpoint response baseline'), None, 'IRP Section 5 must link'),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    reg_path, irp_path, def_path = (os.path.join(tmp, f) for f in ('response.yaml', 'irp.md', 'defaults.yml'))

    def run(reg, irp, defaults):
        yaml.safe_dump(reg, open(reg_path, 'w', encoding='utf-8'), sort_keys=False)
        open(irp_path, 'w', encoding='utf-8').write(irp)
        open(def_path, 'w', encoding='utf-8').write(defaults)
        r = subprocess.run([sys.executable, CHECK, reg_path, irp_path], capture_output=True, text=True,
                           env=dict(os.environ, RESPONSE_DEFENDER=def_path))
        return r.returncode, r.stdout + r.stderr

    code, out = run(json.loads(json.dumps(BASE, default=str)), IRP, DEF)
    if code:
        failed.append('the baseline: ' + out)
    for name, (edit, irp_edit, def_edit, expect) in CASES.items():
        reg, irp, defaults = json.loads(json.dumps(BASE, default=str)), IRP, DEF
        if edit:
            edit(reg)
        for text, change in ((irp, irp_edit), (defaults, def_edit)):
            if change:
                assert text.count(change[0]) == 1, name
        if irp_edit:
            irp = irp.replace(*irp_edit)
        if def_edit:
            defaults = defaults.replace(*def_edit)
        code, out = run(reg, irp, defaults)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The baseline passes, and {len(CASES)} broken copies are rejected')
