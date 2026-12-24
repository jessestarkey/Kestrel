"""Prove check_assistants.py refuses a broken assistant scope or sample, and citations.py
marks unsupported claims. GV-4.7.

Each case copies use-cases.yaml and assistant-samples.yaml to a temporary directory,
breaks one thing, and expects the check to fail on the rule that covers it. The sample
cases put the assistant in use from a quarter long past and build samples from the
clock, so no case depends on today's date. The real registers pass.
Run from the repository root: python tools/ai/test_check_assistants.py
"""
import datetime, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import citations  # noqa: E402

clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def quarters_before_clock(start):
    """Every quarter from start up to, but not including, the clock's quarter."""
    out, d = [], start
    while d <= clock:
        out.append(f'{d.year}-Q{(d.month - 1) // 3 + 1}')
        m = d.month + 3
        d = datetime.date(d.year + (m - 1) // 12, (m - 1) % 12 + 1, 1)
    return out[:-1]


RUNS = str(next(u for u in yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))['use_cases'] if u['id'] == 'AIUC-006')['runs_on']['foundation'])
START = datetime.date(clock.year - 1, 1, 1)
QUARTERS = quarters_before_clock(START)


def samples(missed=0, unsupported=0, version=None, drop=None, size=50, withdrawn=None):
    # The version AIUC-006 runs, from the inventory, unless a case names another.
    version = version or RUNS
    rows = []
    for q in QUARTERS:
        if q == drop:
            continue
        items = [{'finding': f'n{i}', 'missed': i < missed, 'unsupported': i < unsupported} for i in range(size)]
        rows.append({'use_case': 'AIUC-006', 'quarter': q, 'drawn': f'{q[:4]}-{int(q[-1]) * 3:02d}-15', 'model_version': version,
                     'reviewer': 'Notional analyst', 'items': items, **({'withdrawn': withdrawn} if withdrawn else {})})
    return 'samples:\n' + ''.join(f'  - {json.dumps(r)}\n' for r in rows)


IN_USE = ('      in_use: false\n', f'      in_use: {START.isoformat()}\n')
EXERCISED = ('        exercised: 2029-03-24\n', f'        exercised: {clock.isoformat()}\n')
CASES = {
    'a security use case with no scope': ({'use': [('    assistant:\n      function:', '    retired_assistant:\n      function:')]}, '(1)'),
    'an assistant allowed to close': ({'use': [("may_not: [close a finding, suppress a finding, change a finding's severity, declare or close an incident,",
                                                "may_not: [suppress a finding, change a finding's severity,")]}, '(2)'),
    'no owner for the decisions': ({'use': [('decisions: { owner: the analyst on duty,', 'decisions: {')]}, '(2)'),
    'no citation rule': ({'use': [('      citation: Every claim cites', '      citation: Every claim summarizes')]}, '(2)'),
    'a row the vendor register does not permit': ({'use': [('        ccsd_rows: [9, 11, 14]', '        ccsd_rows: [9, 11, 14, 3]')]}, '(3)'),
    'a prohibited row': ({'use': [('        ccsd_rows: [9, 11, 14]', '        ccsd_rows: [9, 11, 14, 13]')]}, '(3)'),
    'a task that may approve': ({'use': [('may_not: [tag a record, close a gap, approve a mapping, suppress a gap]', 'may_not: [tag a record, close a gap, suppress a gap]')]}, '(6)'),
    'a task sending a row outside its boundary': ({'use': [('          ccsd_rows: [11]\n', '          ccsd_rows: [11, 3]\n')]}, '(6)'),
    'a task with no decision owner': ({'use': [('decisions: { owner: the item\'s owning team, through the ISSM,', 'decisions: {')]}, '(6)'),
    'a task for no SIP activity': ({'use': [('          activity: RS-3.7.3\n', '          activity: RS-9.9.9\n')]}, '(6)'),
    'a task with no review record': ({'use': [('          register: tools/ssp/consistency.yaml\n', '          register: tools/ssp/no-such-record.yaml\n')]}, '(6)'),
    'a task with no decision window': ({'use': [('          decide_within_days: 60\n          register: infra/response', '          register: infra/response')]}, '(6)'),
    'a task no prompt serves': ({'use': [('        - id: incident-patterns\n', '        - id: incident-trends\n')]}, '(6)'),
    'IL6 data not excluded': ({'use': [('never: [anything from the IL6 side, ', 'never: [')]}, '(3)'),
    'a model its use case does not name': ({'use': [('        model: foundation\n        accredited', '        model: embedding\n        accredited')]}, '(3)'),
    'no fallback procedure': ({'use': [('        procedure: The analyst triages', '        note: The analyst triages')]}, '(4)'),
    'a fallback exercise overdue': ({'use': [('        exercise_due: ', '        exercise_due: 2000-01-01\n        old_due: ')]}, '(4)'),
    'in use without a fallback exercise': ({'use': [IN_USE, ('        exercised: 2029-03-24\n', '        exercised: null\n')]}, '(4)'),
    'a half-yearly sample': ({'use': [('        cadence: Periodic (Quarterly)\n        team: Security', '        cadence: Periodic (Semi-Annual)\n        team: Security')]}, '(5)'),
    'a sample of 20': ({'use': [('        sample: 50\n', '        sample: 20\n')]}, '(5)'),
    'a quarter with no sample': ({'use': [IN_USE, EXERCISED], 'samples': samples(drop=QUARTERS[0])}, '(5)'),
    'a sample on an old model version': ({'use': [IN_USE, EXERCISED], 'samples': samples(version='an-older-version')}, '(5)'),
    'a breach with no withdrawal': ({'use': [IN_USE, EXERCISED], 'samples': samples(unsupported=3)}, '(5)'),
    'a sample too small': ({'use': [IN_USE, EXERCISED], 'samples': samples(size=10)}, '(5)'),
}
PASSES = {
    'an assistant in use with every sample': {'use': [IN_USE, EXERCISED], 'samples': samples(missed=2, unsupported=1)},
    'a breach the board withdrew': {'use': [IN_USE, EXERCISED], 'samples': samples(unsupported=3, withdrawn='AIRB-2099-001')},
}


def run(edits):
    d = tempfile.mkdtemp()
    try:
        use, smp = os.path.join(d, 'use-cases.yaml'), os.path.join(d, 'assistant-samples.yaml')
        shutil.copy(os.path.join(HERE, 'use-cases.yaml'), use)
        shutil.copy(os.path.join(HERE, 'assistant-samples.yaml'), smp)
        t = open(use, encoding='utf-8').read()
        for old, new in (edits or {}).get('use', []):
            assert t.count(old) == 1, f'the case no longer matches the inventory: {old!r}'
            t = t.replace(old, new)
        open(use, 'w', encoding='utf-8').write(t)
        if (edits or {}).get('samples'):
            open(smp, 'w', encoding='utf-8').write(edits['samples'])
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_assistants.py'), use, smp], capture_output=True, text=True, cwd=ROOT)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
if run(None).returncode:
    failures.append('the real registers fail')
for name, edits in PASSES.items():
    r = run(edits)
    if r.returncode:
        failures.append(f'{name}: expected a pass, got {r.stdout}')
for name, (edits, rule) in CASES.items():
    r = run(edits)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')

# citations.py: a cited claim stands, and an uncited claim or one citing an event the
# finding does not carry is marked unverified.
text, bad = citations.mark('Context line\n- Logon from a new host [evt:a1]\n- Lateral movement likely\n- Data staged [evt:zz]\n', ['a1', 'b2'])
if bad != 2 or not text.startswith(citations.BANNER) or '- Logon from a new host [evt:a1]' not in text or text.count('UNVERIFIED') != 2:
    failures.append(f'citations.py marked the sample wrongly: {text!r}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_assistants.py passes the real registers and {len(PASSES)} good copies, refuses all {len(CASES)} broken copies, '
      'and citations.py marks unsupported claims')
