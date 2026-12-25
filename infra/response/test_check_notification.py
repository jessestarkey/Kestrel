"""Prove page.py builds and routes pages as the register says, and check_notification.py
rejects notification registers that break its rules. RS-1.5.1, RS-1.5.2, and RS-2.5.3.

The page cases run page.py directly. Each check case copies the register and the IRP into
a temporary folder outside the repository, edits one, and runs the check on the copies.
Run from the repository root: python infra/response/test_check_notification.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import page  # noqa: E402

CHECK = os.path.join(HERE, 'check_notification.py')
IRP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')
CFG = page.load()
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


pg = page.build({'key': 'INC-2099-0007', 'severity': 2, 'title': 'Do not send', 'host': 'h1'}, CFG)
expect('a page carries only its ID and severity', set(pg) == {'incident', 'severity', 'routing_key', 'dedup_key', 'summary'} and 'Do not send' not in str(pg))
expect('a page while the service desk is down uses the SOAR ID', page.build({'soar_container': 88, 'severity': 1}, CFG)['incident'] == 'SOAR-88')
expect('severity 4 pages no one', page.build({'key': 'INC-2099-0007', 'severity': 4}, CFG) is None)
for name, rec in [('a page with no ID', {'severity': 1}), ('a page whose ID carries text', {'key': 'INC-2099-0007 host h1', 'severity': 1}),
                  ('a severity with no route', {'key': 'INC-2099-0007', 'severity': 7})]:
    try:
        page.build(rec, CFG)
        expect(f'{name} is refused', False)
    except ValueError:
        expect(f'{name} is refused', True)
r = page.route({'severity': 1, 'team': 'ML Team'}, CFG)
expect('severity 1 pages the ML lead for an ML asset', 'Ingrid Solberg' in r['page_now'] and r['ack_minutes'] == 15)
expect('an unknown team pages the ISSM', 'Marcus Oyelaran' in page.route({'severity': 2, 'team': None}, CFG)['page_now'])
expect('severity 3 waits for business hours', page.route({'severity': 3}, CFG, business_hours=False)['page_now'] == [])

CASES = {
    'a window that differs from the IRP': ('reg', '    ack_minutes: 30\n', '    ack_minutes: 45\n'),
    'a route that leaves out the ISSM': ('reg', '    targets: [security-primary, security-escalation, team-leads]\n', '    targets: [security-primary, team-leads]\n'),
    'a target that is no rotation': ('reg', '    targets: [security-primary]\n', '    targets: [security-night]\n'),
    'an escalation before its window': ('reg', '      - { after_minutes: 240, page: [security-primary], add: [security-backup] }\n', '      - { after_minutes: 60, page: [security-primary], add: [security-backup] }\n'),
    'severity 1 escalating only once': ('reg', '      - { after_minutes: 30, call: cssp-operations-center, to_reach: security-primary }\n', ''),
    'a paging channel without acknowledgment': ('reg', '  sms:\n    service: The paging service, as the second delivery of each page\n    reaches: [security-primary, security-backup, security-escalation, team-leads]\n    acknowledgment: required\n', '  sms:\n    service: The paging service, as the second delivery of each page\n    reaches: [security-primary, security-backup, security-escalation, team-leads]\n    acknowledgment: none\n'),
    'mail that carries incident detail': ('reg', '    content: record-link\n', '    content: incident-detail\n'),
    'a page field beyond ID and severity': ('reg', '  summary: KESTREL {incident} severity {severity}\n', '  summary: KESTREL {incident} severity {severity} {title}\n'),
    'a leg that moves an incident by mail': ('reg', '  - leg: Enterprise Security to SOAR\n    how: The Send to SOAR adaptive response action, under automation.yaml\n    by_mail: false\n', '  - leg: Enterprise Security to SOAR\n    how: The Send to SOAR adaptive response action, under automation.yaml\n    by_mail: true\n'),
    'mail intake left on': ('reg', '    mail_intake: disabled\n', '    mail_intake: enabled\n'),
    'a paging leg with no failure path': ('reg', '    on_failure: "Log the failure for the paging detection, and the CSSP\'s watch officer calls the on-call analyst on the secure phone"\n', ''),
    'a detection that does not exist': ('reg', '  - Pages not reaching the paging service\n', '  - Pages lost\n'),
    'a team with no lead to page': ('reg', '    Data Team: The Data Team lead\n', ''),
    'an IRP route the register does not match': ('irp', '| 2 | Confirmed compromise of a mission-essential asset. Confirmed exposure of CUI inside the boundary. An AI agent acting outside its approved scope. A touch of any decoy or canary credential. | 30 minutes |', '| 2 | Confirmed compromise of a mission-essential asset. Confirmed exposure of CUI inside the boundary. An AI agent acting outside its approved scope. A touch of any decoy or canary credential. | 20 minutes |'),
}
tmp = tempfile.mkdtemp()
try:
    paths = {'reg': os.path.join(tmp, 'notification.yaml'), 'irp': os.path.join(tmp, 'irp.md')}

    def reset():
        shutil.copyfile(os.path.join(HERE, 'notification.yaml'), paths['reg'])
        shutil.copyfile(IRP, paths['irp'])

    def run():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['irp']], capture_output=True, text=True)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'pages built and routed as the register says, and {len(CASES)} broken copies rejected')
