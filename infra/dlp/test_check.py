"""Prove infra/dlp/check.py rejects a broken DLP rule set, rights register, or DMP.
DA-1.5.1 to DA-1.5.4 and DA-1.6.1 to DA-1.6.3.

Each case edits a copy of one file and runs the check against the copies, which are
written outside the repository.
Run from the repository root: python infra/dlp/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'rules': os.path.join(HERE, 'rules.yaml'),
       'rights': os.path.join(HERE, 'rights.yaml'),
       'dmp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md')}
CASES = {
    'a path naming a flow that does not exist': ('rules', '    flows: [F7]\n', '    flows: [F99]\n'),
    'a path with no rule': ('rules', '  cssp-feed:\n', '  email-gateway:\n    what: Mail\n    flows: [F7]\n    enforced_by: The mail relay\n    phase: 1\n  cssp-feed:\n'),
    'a rule on an unnamed path': ('rules', '  - id: DLP-P06\n    path: cssp-feed\n', '  - id: DLP-P06\n    path: email\n'),
    'a rule in an unknown mode': ('rules', '    condition: { words: true }\n    violation: A program codeword or source name from the dirty word list in a pushed file\n    action: warn\n',
                                  '    condition: { words: true }\n    violation: A program codeword or source name from the dirty word list in a pushed file\n    action: quarantine\n'),
    'two rules sharing an ID': ('rules', '  - id: DLP-P06\n', '  - id: DLP-P05\n'),
    'a label rule reading a row the label set lacks': ('rules', '    condition: { rows: ["4"] }\n', '    condition: { rows: ["44"] }\n'),
    'a configuration rule whose setting is gone': ('rules', 'has: \'redirectclipboard: "i:0"\'', 'has: \'redirectclipboard: "i:1"\''),
    'a block rule with no basis': ('rules', "    basis: The VDI host pools' redirection settings (NE-2.7)\n", ''),
    'an exception term past 30 days': ('rules', '  max_days: 30\nexceptions: []', '  max_days: 60\nexceptions: []'),
    'an exception to a rule that does not exist': ('rules', 'exceptions: []', 'exceptions:\n  - { id: DLPX-01, rule: DLP-Z99, approved: 2099-01-01, ends: 2099-01-15 }'),
    'an exception running past its term': ('rules', 'exceptions: []', 'exceptions:\n  - { id: DLPX-01, rule: DLP-P02, approved: 2099-01-01, ends: 2099-03-01 }'),
    'a partner allowed to forward': ('rights', '  rights: [VIEW, PRINT]\n', '  rights: [VIEW, PRINT, FORWARD]\n'),
    'an offline window the DMP does not state': ('rights', '  offline_days: 7\n  # The foreign', '  offline_days: 30\n  # The foreign'),
    'a release that never expires': ('rights', 'max_days: 365,', 'max_days: 3650,'),
    'PDFs wrapped': ('rights', '  formats: [.docx]\n', '  formats: [.docx, .pdf]\n'),
    'internal documents wrapped': ('rights', '  rows: ["4"]\n', '  rows: ["4", "3"]\n'),
    'a monthly revocation exercise': ('rights', '    cadence: Periodic (Quarterly)\n', '    cadence: Periodic (Monthly)\n'),
    'a DMP with no insider risk reviewers': ('dmp', '**Who may see a score.** The Security Team lead, the ISSM, and the PSO.', '**Who may see a score.** The Security Team lead.'),
    'a DMP with no pointer to the rights register': ('dmp', 'blob/main/infra/dlp/rights.yaml', 'blob/main/infra/dlp/drm.yaml'),
    'a DMP listing a rule on the wrong path': ('dmp', '| DLP-P02 | source-push |', '| DLP-P02 | partner-api |'),
}

orig = {k: open(p, encoding='utf-8', newline='').read() for k, p in SRC.items()}
r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py')], capture_output=True, text=True)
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
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), paths['rules'], paths['rights'], paths['dmp']],
                           capture_output=True, text=True)
        assert r.returncode != 0, f'{name}: the check passed a broken copy'
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f'{len(CASES)} broken copies rejected')
