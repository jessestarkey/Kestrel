"""Prove check_threat_intel.py rejects a threat intelligence program that breaks its rules.

Each case edits a copy of the register or the charter and runs the check on the copies.
Run from the repository root: python tools/risk/test_check_threat_intel.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'threat-intel.yaml': read(os.path.join(HERE, 'threat-intel.yaml')),
    'charter.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md')),
}
CASES = {
    'a requirement that changes no decision': ('threat-intel.yaml', '    changes: The remediation order in the enterprise ranking model, and emergency patch decisions\n', ''),
    'a source that answers nothing': ('threat-intel.yaml', '    answers: [4]\n    reaches_kestrel: Imported daily into Splunk\n', '    answers: []\n    reaches_kestrel: Imported daily into Splunk\n'),
    'a source answering a requirement that does not exist': ('threat-intel.yaml', '    answers: [1, 2, 4]\n', '    answers: [1, 2, 9]\n'),
    'a source with no handling': ('threat-intel.yaml', '    handling: Public\n    cost: None\n  - id: mitre', '    cost: None\n  - id: mitre'),
    'a source on a flow that does not exist': ('threat-intel.yaml', '    flow: F31\n    handling: CUI', '    flow: F99\n    handling: CUI'),
    'classified products taken whole': ('threat-intel.yaml', '    releasable_only: true\n', '    releasable_only: false\n'),
    'a requirement no source answers': ('threat-intel.yaml', '    answers: [1, 2, 3]\n    reaches_kestrel: The technique taxonomy', '    answers: [1, 2]\n    reaches_kestrel: The technique taxonomy'),
    'a kind of source neither used nor declined': ('threat-intel.yaml', '  community: declined until Phase 3.', '  community: maybe later.'),
    'a source of a kind the program does not use': ('threat-intel.yaml', '    category: open-source\n    answers: [4]\n    reaches_kestrel: Imported', '    category: commercial\n    answers: [4]\n    reaches_kestrel: Imported'),
    'no rule for dropping a source': ('threat-intel.yaml', '  drop_when: ', '  dropped_if: '),
    'cost never reviewed at renewal': ('threat-intel.yaml', '  cost_at_renewal: true\n', '  cost_at_renewal: false\n'),
    'no accountable role': ('threat-intel.yaml', '  accountable: ISSM\n', ''),
    'an unknown staffing model': ('threat-intel.yaml', '  staffing: internal\n', '  staffing: volunteer\n'),
    'a half position with no reason': ('threat-intel.yaml', '  share_why: ', '  share_note: '),
    'access through a group the baseline lacks': ('threat-intel.yaml', '  access: [KESTREL Security Readers]\n', '  access: [KESTREL Intelligence Analysts]\n'),
    'a curriculum that does not exist': ('threat-intel.yaml', '  training: security-operations\n', '  training: threat-intelligence\n'),
    'a charter missing a requirement': ('charter.md', '4. What is being exploited in the products KESTREL runs?\n', ''),
    'a charter source table that differs': ('charter.md', '| CISA\'s Known Exploited Vulnerabilities catalog | 4 |', '| CISA\'s Known Exploited Vulnerabilities catalog | 1, 4 |'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_threat_intel.py'), os.path.join(tmp, 'threat-intel.yaml'),
                            os.path.join(tmp, 'charter.md')], capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_threat_intel.py'), os.path.join(tmp, 'threat-intel.yaml'),
                        os.path.join(tmp, 'charter.md')], capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
