"""Prove check_ddos.py refuses each way the denial-of-service layers could drift apart.

Each case writes a broken copy of one file into a copy of the repository and expects the
check to fail. The copy is removed afterward.
Run from the repository root: python infra/network/test_check_ddos.py
"""
import glob, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
FILES = ['infra/network/check_ddos.py', 'infra/network/ddos.yaml', 'infra/network/waf.yaml', 'infra/network/rulebase.yaml',
         'infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json', 'tools/inherited/providers.yaml',
         'infra/landing-zone/edge/kestrel.auto.tfvars', 'infra/splunk/detections/ddos.yaml',
         'tools/github/wiki/Configuration-Management-Plan.md']
FILES += sorted({os.path.relpath(f, ROOT).replace(os.sep, '/') for f in glob.glob(os.path.join(ROOT, 'infra', '**', '*.tf'), recursive=True)
                 if '.terraform' not in f} - set(FILES))
D, E, P, A = 'infra/network/ddos.yaml', 'infra/landing-zone/edge/main.tf', 'infra/network/panorama/main.tf', 'infra/network/aci/main.tf'
CASES = {
    'a public IP without a plan': [('infra/landing-zone/edge/extra.tf', None, 'resource "azurerm_public_ip" "x" {}\n')],
    'the deny policy dropped from the initiative': [('infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json',
                                                     '"policyDefinitionName": "kestrel-deny-public-ip"', '"policyDefinitionName": "kestrel-other"')],
    'an upstream provider the register does not hold': [(D, '  provider: disa\n', '  provider: someone\n')],
    'an application without a ceiling': [('infra/network/waf.yaml', '    ceiling_per_minute: 1000\n', '')],
    'a ceiling too close to the per-client limit': [('infra/network/waf.yaml', '    ceiling_per_minute: 1000\n', '    ceiling_per_minute: 200\n')],
    'a ceiling grouped by client': [(E, 'group_rate_limit_by  = "None"', 'group_rate_limit_by  = "ClientAddr"')],
    'a zone without thresholds': [(D, 'zones: [hub-management]', 'zones: []')],
    'a zone in two classes': [(D, 'zones: [hub-management]', 'zones: [hub-management, dmz]')],
    'thresholds that do not rise': [(D, 'icmp: [100, 200, 400]', 'icmp: [400, 200, 100]')],
    'spoofed sources kept': [(D, 'discard_ip_spoof: true', 'discard_ip_spoof: false')],
    'the panorama root not building profiles': [(P, 'resource "panos_zone_protection_profile" "zone"', 'resource "panos_zone_protection_profile" "other"')],
    'storm control that only logs': [(D, '  action: shutdown', '  action: log')],
    'a broadcast limit too high': [(D, '  broadcast_percent: 1\n', '  broadcast_percent: 20\n')],
    'the aci root not building storm control': [(A, '"stormctrlIfPol"', '"otherPol"')],
    'no detection of floods from inside': [('infra/splunk/detections/ddos.yaml', 'src_zone!="outside"', 'src_zone="dmz"')],
    'the CMP not naming the register': [('tools/github/wiki/Configuration-Management-Plan.md', 'infra/network/ddos.yaml', 'the register')],
}


def run(edits):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        for f, old, new in edits:
            p = os.path.join(d, f)
            if old is None:
                open(p, 'w', encoding='utf-8').write(new)
                continue
            t = open(p, encoding='utf-8').read()
            assert old in t, f'the case no longer matches {f}: {old!r}'
            open(p, 'w', encoding='utf-8').write(t.replace(old, new))
        return subprocess.run([sys.executable, os.path.join(d, FILES[0]), d], capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)


checks = []
good = run([])
checks.append(('the check accepts the repository', good.returncode == 0))
if good.returncode:
    print(good.stdout)
for name, edits in CASES.items():
    checks.append((f'refuses {name}', run(edits).returncode != 0))
failed = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(f"{'ok' if ok else 'FAILED'}: {n}")
if failed:
    sys.exit(f'{len(failed)} checks failed')
print(f'{len(checks)} checks of the denial-of-service check hold')
