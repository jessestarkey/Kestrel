"""Prove infra/response/check_evidence.py rejects a broken evidence store register,
forensic toolchain register, or IRP Section 4. RS-2.3.2 to RS-2.3.4.

Each case edits a copy of one file and runs the check against the copies, which are
written outside the repository.
Run from the repository root: python infra/response/test_check_evidence.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'store': os.path.join(HERE, 'evidence-store.yaml'),
       'forensics': os.path.join(HERE, 'forensics.yaml'),
       'irp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')}
CASES = {
    'a governance-mode lock': ('store', 'object_lock: { mode: compliance,', 'object_lock: { mode: governance,'),
    'a lock shorter than the longest class': ('store', 'default_retention_days: 1095', 'default_retention_days: 365'),
    'a copy at the alternate site': ('store', 'with no copy at the alternate site', 'with a third copy at the backup site'),
    'a store that is backed up': ('store', '  backup: excluded\n', '  backup: daily\n'),
    'a Platform Team principal': ('store', 'soar-evidence: { group: kestrel-soar-evidence, team: Security Team,', 'soar-evidence: { group: kestrel-soar-evidence, team: Platform Team,'),
    'a Tier 0 administrator as a responder': ('store', 'members: [Priya Raman, Tomás Herrera, Kendra Voss]', 'members: [Priya Raman, Tomás Herrera, Owen Pritchard]'),
    'a grant that can delete': ('store', '- { principal: soar-evidence, actions: ["s3:PutObject"]', '- { principal: soar-evidence, actions: ["s3:PutObject", "s3:DeleteObject"]'),
    'a SOAR writer that reads back': ('store', '- { principal: soar-evidence, actions: ["s3:PutObject"]', '- { principal: soar-evidence, actions: ["s3:PutObject", "s3:GetObject"]'),
    'a responder who places holds': ('store', '"s3:ListBucket", "s3:PutObject"], prefixes: [captures/, custody/, working/] }', '"s3:ListBucket", "s3:PutObject", "s3:PutObjectLegalHold"], prefixes: [captures/, custody/, working/] }'),
    'a workstation that reaches originals': ('store', 'prefixes: [working/, findings/] }', 'prefixes: [captures/, working/, findings/] }'),
    'a custody record with no actor': ('store', 'fields: [seq, item, incident, event, actor, time,', 'fields: [seq, item, incident, event, time,'),
    'a retention class the IRP does not state': ('store', 'evidence: Captures from a severity 3 or 4 incident, kept_years: 1 }', 'evidence: Captures from a severity 3 or 4 incident, kept_years: 2 }'),
    'a legal hold trigger the IRP lacks': ('store', '      - A safety investigation involves an aircraft or ground equipment\n', '      - A safety investigation involves an aircraft or ground equipment\n      - A congressional inquiry names the incident\n'),
    'a workstation in another segment': ('forensics', '  segment: dc-forensics\n', '  segment: dc-security-monitoring\n'),
    'a workstation that takes connections': ('forensics', '    inbound: none\n', '    inbound: ssh from the security monitoring segment\n'),
    'a tool with no purpose': ('forensics', '    examines: Memory captures, for processes, network state, and injected code\n', ''),
    'findings outside the workstation grant': ('forensics', 'finding: "findings/{incident}/{finding}"', 'finding: "results/{incident}/{finding}"'),
    'an IRP with no pointer to the register': ('irp', 'infra/response/evidence-store.yaml', 'infra/response/evidence.yaml'),
}

orig = {k: open(p, encoding='utf-8', newline='').read() for k, p in SRC.items()}
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_evidence.py')], capture_output=True, text=True)
assert r.returncode == 0, f'the real registers must pass:\n{r.stdout}{r.stderr}'
tmp = tempfile.mkdtemp()
try:
    for name, (which, old, new) in CASES.items():
        text = orig[which].replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {os.path.basename(SRC[which])}'
        paths = {}
        for k, p in SRC.items():
            paths[k] = os.path.join(tmp, os.path.basename(p))
            open(paths[k], 'w', encoding='utf-8', newline='\n').write(text.replace(old, new) if k == which else orig[k].replace('\r\n', '\n'))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_evidence.py'), paths['store'], paths['forensics'], paths['irp']],
                           capture_output=True, text=True)
        assert r.returncode != 0, f'{name}: the check passed a broken copy'
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f'{len(CASES)} broken copies rejected')
