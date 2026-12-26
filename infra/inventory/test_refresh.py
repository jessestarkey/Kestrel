"""Prove refresh.py rejects a broken refresh register, on a fixed date.

Each case edits a copy of refresh.yaml, or of the sample Assets export, and runs the
forecast on 2028-10-18, when both risk acceptances the register cites are in force.
Run from the repository root: python infra/inventory/test_refresh.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'refresh.yaml'), encoding='utf-8').read()
ASSETS = json.load(open(os.path.join(HERE, 'fixtures', 'inventory.json'), encoding='utf-8'))
AS_OF = '2028-10-18'
CASES = {
    'a platform inside its lead time with no plan': ('    lead_days: 540\n    refresh: null\n\n  # The forecast entered the lead time',
                                                     '    lead_days: 2000\n    refresh: null\n\n  # The forecast entered the lead time'),
    # ACC-2028-004 and ACC-2028-005 closed with their platforms, so these cases use
    # PostgreSQL 18's plan and the payload workstation's authority.
    'a refresh finishing after support ends': ('      starts: 2030-05-01\n      completes: 2030-10-31\n', '      starts: 2030-05-01\n      completes: 2030-12-31\n'),
    'a platform past support with nothing authorizing it': ('    kept_past_support:\n      by: CCSD tailoring action 3\n      offsetting: [Its own OT zone segment, Threat Prevention at its single conduit, Trellix Application Control, Tighter Guardian and Splunk thresholds]\n      until: 2028-12-31\n', ''),
    'an authority that is no acceptance in force': ('      by: CCSD tailoring action 3\n', '      by: ACC-2028-777\n'),
    'staying past support with no offsetting controls': ('      offsetting: [Its own OT zone segment, Threat Prevention at its single conduit, Trellix Application Control, Tighter Guardian and Splunk thresholds]\n', ''),
    'an authority ending before the refresh does': ('Tighter Guardian and Splunk thresholds]\n      until: 2028-12-31\n', 'Tighter Guardian and Splunk thresholds]\n      until: 2028-11-30\n'),
    'a refresh plan with no owner': ('      owner: IT Operations\n      record: A change under CMP Section 2\n', '      record: A change under CMP Section 2\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    reg, assets = os.path.join(tmp, 'refresh.yaml'), os.path.join(tmp, 'assets.json')
    json.dump(ASSETS, open(assets, 'w', encoding='utf-8'))

    def run():
        return subprocess.run([sys.executable, os.path.join(HERE, 'refresh.py'), '--register', reg, '--assets', assets, '--as-of', AS_OF],
                              capture_output=True, text=True)

    open(reg, 'w', encoding='utf-8').write(ORIG)
    if run().returncode:
        failed.append('the register as it stands')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches refresh.yaml'
        open(reg, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(reg, 'w', encoding='utf-8').write(ORIG)
    json.dump(ASSETS[:1] + [dict(ASSETS[1], **{'end-of-support': ''})], open(assets, 'w', encoding='utf-8'))
    r = run()
    if r.returncode == 0:
        failed.append('an asset with no end-of-support tag')
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: an asset with no end-of-support tag")
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: ' + ', '.join(failed))
print(f'{len(CASES) + 1} broken registers rejected, and the register as it stands accepted')
