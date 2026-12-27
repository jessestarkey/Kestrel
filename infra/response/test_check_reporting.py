"""Prove reporting.py lists the reports an incident owes, and check_reporting.py rejects
reporting registers that break its rules. RS-1.6.1 to RS-1.6.4.

The deadline cases run reporting.py directly on records discovered in 2099, so they never
depend on the demo clock. Each check case copies the register and the IRP into a temporary
folder outside the repository, edits one, and runs the check on the copies.
Run from the repository root: python infra/response/test_check_reporting.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import reporting  # noqa: E402

CHECK = os.path.join(HERE, 'check_reporting.py')
IRP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')
CFG = reporting.load()
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


d = {x['obligation']: x for x in reporting.due({'severity': 1, 'discovered': '2099-03-01T10:00:00+00:00', 'partner_data': True}, CFG)}
expect('severity 1 tells the AO within 1 hour of discovery', d['AO']['due'] == '2099-03-01T11:00:00+00:00')
expect('a partner notice falls 24 hours after the AO deadline', d['Partner nations']['due'] == '2099-03-02T11:00:00+00:00')
expect('every declared incident reaches the CSSP at declaration', d['CSSP']['due'] == '2099-03-01T10:00:00+00:00')
d = {x['obligation']: x for x in reporting.due({'severity': 3, 'discovered': '2099-03-01T10:00:00Z', 'performer_laptop': True, 'personal_information': True}, CFG)}
expect('a performer laptop owes DC3 within 72 hours', d['DC3']['due'] == '2099-03-04T10:00:00+00:00' and d['DC3']['reports'] == 'The performer')
expect('a breach tells the privacy officer within 1 hour', d['DoD component privacy office']['due'] == '2099-03-01T11:00:00+00:00')
expect('severity 3 goes to the AO in the monthly report', d['AO']['due'] == 'The monthly continuous monitoring report')
expect('no vendor report unless a vendor product is involved', 'Vendor' not in d)

CASES = {
    'a deadline that differs from the IRP': ('reg', '    deadline_text: 72 hours, under DFARS 252.204-7012\n', '    deadline_text: 96 hours, under DFARS 252.204-7012\n'),
    'an IRP row with no obligation': ('reg', '  - obligation: DoD reporting chain\n', '  - obligation: DoD chain\n'),
    'an unknown trigger': ('reg', '    trigger: vendor-product\n', '    trigger: vendor-mood\n'),
    'an obligation with no approver': ('reg', '    approves: The foreign disclosure officer\n', ''),
    'a deadline measured after a missing obligation': ('reg', '    after: AO\n', '    after: Board\n'),
    'a partner notice slower than its agreement': ('reg', '    deadline_hours: 24\n', '    deadline_hours: 48\n'),
    'a DC3 deadline that is not 72 hours': ('reg', '    deadline_hours: 72\n', '    deadline_hours: 96\n'),
    'a performer that tells KESTREL late': ('reg', '    kestrel_told_hours: 1\n', '    kestrel_told_hours: 24\n'),
    'a vendor clause the library lacks': ('reg', 'KC-11 or KC-12', 'KC-11 or KC-19'),
    'a missing delivery record': ('reg', '    delivery: evidence/RS/RS-1/RS-1.6/RS-1.6.2/delivery-partner-nations.md\n  - obligation: DoD component', '    delivery: evidence/RS/RS-1/RS-1.6/RS-1.6.2/delivery-partners.md\n  - obligation: DoD component'),
    'no disclosure rules for a vendor': ('reg', '  - audience: A vendor\n', '  - audience: A supplier\n'),
    'a different spokesperson': ('reg', 'spokesperson: program manager\n', 'spokesperson: chief engineer\n'),
    'coordination that never verifies the fix': ('reg', 'Exploited-Vulnerability Closure Verification', 'the vendor'),
    # RS-1.6.4. Sharing during an active incident.
    'sharing with no release determination': ('reg', '    determined_by: The ISSM\n', '    determined_by: The incident lead\n'),
    'a release recorded after the share': ('reg', '    recorded_on: The incident record, before anything leaves\n', '    recorded_on: The incident record, afterwards\n'),
    'handling that keeps personal information': ('reg', '      - Personal information\n', ''),
    'handling that allows classified context': ('reg', '    never: Anything classified. Classified', '    never: Nothing beyond the rules. Classified'),
    'a partner with no direction': ('reg', '      direction: inbound\n', '      direction: sideways\n'),
    'a partner on a flow the System Description lacks': ('reg', '      flows: [F11, F31]\n', '      flows: [F11, F99]\n'),
    'a partner on an agreement the register lacks': ('reg', '      agreements: [performer]\n', '      agreements: [performer-b]\n'),
    'an indicator source with no vetting source': ('reg', '      threat_intel_source: dc3-dibcs\n', ''),
    'a party the SIP names with no partner entry': ('reg', '    - id: privacy-office\n', '    - id: privacy\n'),
    'a missing correlation delivery': ('reg', 'delivery-cssp-correlation.md', 'delivery-cssp.md'),
    'joining an ISAC here': ('reg', '  isac: none\n', '  isac: an ISAC\n'),
    'an IRP with no sharing paragraph': ('irp', '**Sharing during an active incident.**', '**Exchange with the CSSP.**'),
    'a coordination record with no committed date': ('reg', '  records: []\n', '  records:\n    - { incident: INC-2099-0001, supplier: splunk }\n'),
}
tmp = tempfile.mkdtemp()
try:
    paths = {'reg': os.path.join(tmp, 'reporting.yaml'), 'irp': os.path.join(tmp, 'irp.md')}

    def reset():
        shutil.copyfile(os.path.join(HERE, 'reporting.yaml'), paths['reg'])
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
print(f'reports listed with their deadlines, and {len(CASES)} broken copies rejected')
