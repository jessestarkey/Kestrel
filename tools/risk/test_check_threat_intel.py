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
    'a kind of source neither used nor declined': ('threat-intel.yaml', '  community: declined. KESTREL contributes', '  community: maybe. KESTREL contributes'),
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
    'a producer mapped to no source': ('threat-intel.yaml', '-6b2c9d1f8e73: dc3-dibcs\n', '-6b2c9d1f8e73: dc3\n'),
    'a government source with no producer': ('threat-intel.yaml', '    identity--9e2d4f60-7a1b-4c35-8e09-3f6b1d2a7c58: dod-intelligence\n', ''),
    'a floor above the admission mark': ('threat-intel.yaml', '    floor: 30\n', '    floor: 60\n'),
    'no deduction for a list-only indicator': ('threat-intel.yaml', '    list_only: 30\n', '    list_only: 0\n'),
    'no age limit': ('threat-intel.yaml', '  max_age_days: 180\n', ''),
    'an observable seen by no real source': ('threat-intel.yaml', '{ seen_by: [dns], expiry_days: 90 }', '{ seen_by: [resolvers], expiry_days: 90 }'),
    'an observable kept for years': ('threat-intel.yaml', '{ seen_by: [platform-alerts, windows-hosts], expiry_days: 365 }', '{ seen_by: [platform-alerts, windows-hosts], expiry_days: 1000 }'),
    'vetting on a flow that does not exist': ('threat-intel.yaml', '  flow: F31\n  pull_minutes: 60\n', '  flow: F99\n  pull_minutes: 60\n'),
    'a hand-off that drops the expiry': ('threat-intel.yaml', '  carries: [source, confidence, valid_until]\n', '  carries: [source, confidence]\n'),
    'a hand-off to somewhere else': ('threat-intel.yaml', '  to: Indicator of Compromise (IOC) Feed Management\n', '  to: The firewalls\n'),
    'a stall detection that does not exist': ('threat-intel.yaml', '  stall_detection: Vetted indicator hand-off stalled\n', '  stall_detection: Hand-off quiet\n'),
    'a stall alert inside two intervals': ('threat-intel.yaml', '  stall_alert_minutes: 240\n', '  stall_alert_minutes: 90\n'),
    'a charter with another admission mark': ('charter.md', 'admitted at a confidence of 50 or more', 'admitted at a confidence of 40 or more'),
    # RK-2.3.1, sharing participation.
    'a membership that is no source': ('threat-intel.yaml', '    - id: dc3-dibcs\n      program:', '    - id: dc3\n      program:'),
    'a membership on an agreement never executed': ('threat-intel.yaml', '      agreement: C31\n', '      agreement: C99\n'),
    'a membership with no delivery on file': ('threat-intel.yaml', 'delivery: evidence/RK/RK-2/RK-2.3/RK-2.3.1/delivery-cssp-contribution.md', 'delivery: evidence/RK/RK-2/RK-2.3/RK-2.3.1/missing.md'),
    'a second path for contributions': ('threat-intel.yaml', '      direction: [receive]\n      receives: Sanitized', '      direction: [receive, contribute]\n      receives: Sanitized'),
    'a release decided below the ISSM': ('threat-intel.yaml', '    determination_by: ISSM\n', '    determination_by: Security Team\n'),
    'a red marking allowed out': ('threat-intel.yaml', '      TLP:AMBER: marking-definition--f88d31f6-486f-44da-b317-01333bde0b82\n',
                                  '      TLP:AMBER: marking-definition--f88d31f6-486f-44da-b317-01333bde0b82\n      TLP:RED: marking-definition--5e57c739-391a-4eb3-b6be-7d15ca92d5ed\n'),
    'contributions signed as the CSSP': ('threat-intel.yaml', '    identity: identity--3d8f1a52-6c7e-4b09-a1d4-e25f7c90b318\n', '    identity: identity--5b0c1e7a-2f43-4c8e-9d61-0a7f3e2b9c14\n'),
    'no own domains named': ('threat-intel.yaml', '      domains: [kestrel.mil]\n', '      domains: []\n'),
    'a declined program with no reason': ('threat-intel.yaml', '      why: KESTREL is a government program', '      note: KESTREL is a government program'),
    'a charter without the sharing rules': ('charter.md', '**Sharing participation.**', '**Sharing.**'),
    # RK-2.1.3, the maturity assessment.
    'a maturity model other than CTI-CMM': ('threat-intel.yaml', '  model: CTI-CMM\n', '  model: CMMI\n'),
    'a target that is no CTI-CMM level': ('threat-intel.yaml', '  target: CTI2\n', '  target: CTI4\n'),
    'a maturity review every two years': ('threat-intel.yaml', '  cadence: annual\n  by: Security Team (ISSM)\n  dimensions:', '  cadence: biennial\n  by: Security Team (ISSM)\n  dimensions:'),
    'a dimension the SADD does not name': ('threat-intel.yaml', '    analyst-throughput: { domain: WORKFORCE,', '    feed-volume: { domain: WORKFORCE,'),
    'a dimension left unscored': ('threat-intel.yaml', '        analyst-throughput:\n          level: CTI2\n', '        analyst-hours:\n          level: CTI2\n'),
    'a score with no evidence': ('threat-intel.yaml', '          evidence: Three products changed a decision, listed below.\n', ''),
    'a low score with no shortfall': ('threat-intel.yaml', '          dimension: source-utility\n', '          dimension: analyst-throughput\n'),
    'a decision citing a record that does not exist': ('threat-intel.yaml', 'refs: [RISK-2028-010, GAP-02]', 'refs: [RISK-2028-099, GAP-02]'),
    'no decision named': ('threat-intel.yaml', '      decisions:\n', '      decisions_old:\n'),
    'a shortfall with no improvement item': ('threat-intel.yaml', "          action: The ISSM asks the cleared point of contact for sanitized reporting on AI and agent attacks, and the analyst reviews the answer at the next source review\n          item: An improvement item in the Security Team's Jira backlog\n",
                                             "          action: The ISSM asks the cleared point of contact for sanitized reporting on AI and agent attacks, and the analyst reviews the answer at the next source review\n"),
    'a shortfall on a closed risk': ('threat-intel.yaml', '          register: RISK-2028-010\n', '          register: RISK-2028-002\n'),
    'a shortfall with neither a risk nor a reason': ('threat-intel.yaml', '          why: Both sources duplicate', '          note: Both sources duplicate'),
    'no next assessment date': ('threat-intel.yaml', '      next_due: 2030-12-31\n', ''),
    'a charter without the maturity target': ('charter.md', 'aims at CTI2 (Advanced)', 'aims at the advanced level'),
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
