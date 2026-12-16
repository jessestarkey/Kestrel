"""Prove status_report.py drafts a report that covers what GV-5.10.3 requires.

It drafts the first quarter after the interim authorization to test, and confirms the
draft names every condition, every Security Impact Analysis record still waiting to be
reported, and the dated triggers ahead. It also confirms a malformed cycle is refused.
Run from the repository root: python tools/authorization/test_status_report.py
"""
import glob, os, re, subprocess, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import status_report as S  # noqa: E402

text = S.report('2028-Q1')
iatt = yaml.safe_load(open(os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
pending = [re.search(r'\| SIA Record ID \| (\S+) \|', open(p, encoding='utf-8').read()).group(1)
           for p in glob.glob(os.path.join(ROOT, 'tools', 'github', 'wiki', 'SIA-*.md'))
           if re.search(r'Reported in Periodic Authorization Status Reporting[^\n]*\| Pending \|', open(p, encoding='utf-8').read())]
failed = []
for c in iatt['conditions']:
    if f"| {c['id']}: " not in text:
        failed.append(f"condition {c['id']} missing")
for r in pending:
    if f'| {r} |' not in text:
        failed.append(f'{r} missing')
if 'Tailoring action 6' not in text or '2028-12-31 | Reauthorization' not in text:
    failed.append('the dated triggers ahead are missing')
if S.quarter('2028-Q4') != (S.dt.date(2028, 10, 1), S.dt.date(2028, 12, 31)):
    failed.append('the fourth quarter ends on the wrong day')
r = subprocess.run([sys.executable, os.path.join(HERE, 'status_report.py'), '2028-13'], capture_output=True, text=True)
if r.returncode == 0:
    failed.append('a malformed cycle was accepted')
if failed:
    sys.exit('\n'.join(failed))
print(f"The 2028-Q1 draft covers {len(iatt['conditions'])} conditions and {len(pending)} pending SIA records, and a malformed cycle is refused")
