"""Prove tools/sip/check.py passes the plan and rejects each broken copy for its own reason.

Each case edits a copy of docs/04-sip and runs the check on the copy. A revision still
awaiting its version number and date takes the demo clock's date first.
Run from the repository root: python tools/sip/test_check.py
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check.py')
DOCS = os.path.join(ROOT, 'docs', '04-sip')
CLOCK = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
TAKEN = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['taken']


def prepare(text):
    text = text.replace('DATE-PENDING', CLOCK)
    if re.search(r'^\| NEXT \|', text, re.M):
        text = re.sub(r'^\| SIP Version \| [^|]+ \|', '| SIP Version | NEXT |', text, flags=re.M)
    return text


# Each case: (file, pattern, replacement, text the failure must name).
CASES = {
    'a record whose status is stale': ('12-risk.md', r'^\*\*Status:\*\* .*$', '**Status:** Blocked', 'Rebuild'),
    'another approving authority': ('index.md', r'^\| Approving Authority \| KESTREL program manager', '| Approving Authority | Configuration Control Board', 'must be the program manager'),
    'an approval date that is not the approval row\'s': ('index.md', r'^\*\*Approval Date:\*\* .*$', '**Approval Date:** 2026-01-01.', 'approval date must be the date'),
    'an approval that names no program manager': ('index.md', r'^\*\*Approved By:\*\* Dana Whitfield, the KESTREL program manager', '**Approved By:** The chief engineer', 'must name the program manager'),
    'a plan built on an old SADD': ('index.md', r'^\| Source SADD Version \| [0-9.]+,', '| Source SADD Version | 0.9,', 'SADD in force'),
    'a yearly review': ('index.md', r'^\*\*Review Cadence:\*\* quarterly', '**Review Cadence:** annually', 'reviewed quarterly'),
    'a version the history does not end on': ('index.md', r'^\| SIP Version \| [^|]+ \|', '| SIP Version | 0.1 |', 'but the history ends at'),
    'a history that runs backwards': ('index.md', r'^\| 0\.2 \| 2026-11-20 \|', '| 0.2 | 2026-10-01 |', 'must run forward'),
    'no board snapshot cited': ('index.md', re.escape(TAKEN), 'the last snapshot', 'does not cite the board snapshot'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, case in [('the plan', None)] + list(CASES.items()):
        d = os.path.join(tmp, re.sub(r'\W+', '-', name))
        shutil.copytree(DOCS, d)
        idx = os.path.join(d, 'index.md')
        text = prepare(open(idx, encoding='utf-8').read())
        open(idx, 'w', encoding='utf-8').write(text)
        if case:
            f, pattern, repl, expect = case
            p = os.path.join(d, f)
            text = open(p, encoding='utf-8').read()
            new, n = re.subn(pattern, repl, text, count=1, flags=re.M)
            if n != 1 or new == text:
                failed.append(f'{name}: the case no longer changes {f}')
                continue
            open(p, 'w', encoding='utf-8').write(new)
        r = subprocess.run([sys.executable, CHECK, d], capture_output=True, text=True)
        out = r.stdout + r.stderr
        if not case:
            if r.returncode:
                failed.append('the plan: ' + out)
        elif r.returncode == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The plan passes, and {len(CASES)} broken copies are rejected')
