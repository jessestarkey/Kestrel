"""Prove check.py rejects an authorization record that breaks one of its rules.

Each case edits a copy of iatt.yaml, or of the adjudication log, runs the check on the
copies, and expects the check to name the broken rule. The committed record must pass.
The ATO decision of 2030-08-30 closed every condition, so the cases edit a base copy with
C4, C5, C15, and T5 open again as they stood on 2030-08-29, T5 awaiting the AO, so the
rules for open conditions, plan steps, and the awaiting state still have entries to test.
The base must pass as well.
Run from the repository root: python tools/authorization/test_check.py
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = {'iatt': open(os.path.join(HERE, 'iatt.yaml'), encoding='utf-8').read(),
        'adj': open(os.path.join(HERE, 'adjudication.yaml'), encoding='utf-8').read()}
AWAIT = ('    awaiting_ao: { sent: 2030-07-03, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md, awaits: '
         '"The AO\'s direction on testing under Amendment 1 while the SCA\'s written concurrence is not on file", answer_due: 2030-08-31 }\n')


def reopen(text, cid, awaiting=None):
    """The record with one closed condition open again, its carried steps open, and its answer pending."""
    start = text.index(f'  - id: {cid}\n')
    end = text.find('\n  - id: ', start + 1)
    end = len(text) if end < 0 else end + 1
    block = re.sub(r'    status: Closed\n(?:    closed: .*\n|    #.*\n|    ruling: .*\n)*', '    status: Open\n', text[start:end], count=1)
    block = re.sub(r'status: carried, carried_as: \w+, note: "[^"]*" }', 'status: open }', block)
    if awaiting:
        block = re.sub(r'    answered: \[.*\]\n', awaiting, block, count=1)
    return text[:start] + block + text[end:]


BASE = ORIG['iatt']
for cid in ('C4', 'C5', 'C15'):
    BASE = reopen(BASE, cid)
BASE = reopen(BASE, 'T5', AWAIT)
C4 = '    due: 2030-08-31\n    poam: null\n    set_by: IATT-2028-EXT\n    amended_by: [{ by: IATT-2028-EXT2, due_was: 2030-05-31 }]\n    status: Open\n    plan:\n      - { action: "Establish'
D = 'evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md'
# Each case: the file it edits, the text it replaces, the replacement, and what the check must say.
CASES = {
    'a grant after the demo clock': ('iatt', '  granted: 2028-02-04\n', '  granted: 2099-02-04\n', 'on or before the demo clock'),
    'an ATO decision after the end': ('iatt', '  ato_decision: 2030-08-30\n', '  ato_decision: 2030-09-30\n', 'must fall on or before the end'),
    'a deferred ATO decision the log shows under review': ('adj', '    status: deferred\n', '    status: under review\n', 'deferred on this date'),
    'an addendum due after the new decision date': ('iatt', 'addendum_due: 2030-07-31, record:', 'addendum_due: 2030-09-30, record:', 'addendum due by the new decision date'),
    'a flow the system description lacks': ('iatt', '  - { flow: F28, purpose:', '  - { flow: F99, purpose:', 'not a flow'),
    'a flow both connected and excluded': ('iatt', '  - { flow: F7, reason:', '  - { flow: F14, reason:', 'both connected and excluded'),
    'an aircraft flow not limited to the test assets': ('iatt', '  limited_to_test_assets: [F1, F2, F3, F6, F34]\n', '  limited_to_test_assets: [F1, F2, F3, F6]\n', 'not limited'),
    'no test assets': ('iatt', '  test_assets: [spare aircraft, the simulator]\n', '  test_assets: []\n', 'no test assets'),
    'an owner the SIP does not assign': ('iatt', '    poam: POAM-2028-003\n', '    poam: POAM-2028-003\n    owner: Contractor X\n', 'not a team'),
    'a POA&M item that does not exist': ('iatt', '    poam: POAM-2028-001\n', '    poam: POAM-2028-009\n', 'not in the POA&M'),
    'a POA&M item finishing after its condition': ('iatt', '    due: 2028-06-30\n    poam: POAM-2028-001\n', '    due: 2028-05-31\n    poam: POAM-2028-001\n', 'scheduled to finish after'),
    'an open condition past due': ('iatt', '    due: 2030-08-31\n    poam: null\n    set_by: ATO-2029\n', '    due: 2030-08-15\n    poam: null\n    set_by: ATO-2029\n', 'past due with no closure'),
    # The record's own form from 2029-07-01 to 2030-01-07: C4 past its date, open only
    # because it named the extension request the AO had not decided.
    'a condition carried past its date by a pending request': (
        'iatt', C4, C4.replace('2030-05-31', '2029-06-30').replace('set_by', 'carried_by'), 'a pending request carries no condition'),
    'an extension the log shows only under review': (
        'adj', '    status: determined\n    submitted: 2029-06-18\n', '    status: under review\n    submitted: 2029-06-18\n', 'does not show the AO determined'),
    'an extension the log does not hold': (
        'iatt', '  - id: IATT-2028-EXT\n    requested: 2029-06-18\n', '  - id: IATT-2099-EXT\n    requested: 2029-06-18\n', 'does not hold'),
    'an end the last extension does not give': ('iatt', '  ends: 2030-08-31\n', '  ends: 2030-08-30\n', 'the last extension ends'),
    'a lapse that does not cover the gap': ('iatt', '  - from: 2029-07-01\n', '  - from: 2029-08-01\n', 'must be recorded'),
    'a lapse recorded before the decision': ('iatt', '    recorded: 2030-01-15\n', '    recorded: 2029-12-15\n', 'recording date'),
    'a closed condition with no closing date': ('iatt', '    closed: 2030-01-15\n', '', 'a closed condition needs'),
    'a condition due after the authorization ends': ('iatt', '    due: 2030-04-16\n', '    due: 2030-09-30\n', 'due after the authorization ends'),
    'a plan step owned by no SIP team': ('iatt', "before the milestone's date\", owner: Security Team", "before the milestone's date\", owner: Nobody", 'each plan step'),
    'a plan step past its date': ('iatt', "the summary it corrects\", owner: Security Team, due: 2030-08-31", "the summary it corrects\", owner: Security Team, due: 2029-05-31", 'past its date and not done'),
    'a watched item past the limit with no AO decision': ('iatt', f'        - {{ poam: POAM-2030-032, date: 2030-05-31, by: ATO-2029, allows: 2030-09-30, decision: "Carried to 2030-09-30, and no further move will be granted", record: {D} }}\n', '', 'with no AO decision recorded'),
    'a watched item past the date the AO allows': ('iatt', 'poam: POAM-2030-032, date: 2030-05-31, by: ATO-2029, allows: 2030-09-30', 'poam: POAM-2030-032, date: 2030-05-31, by: ATO-2029, allows: 2030-08-31', 'the latest the AO'),
    'a slip of a watched item reported after it moved': ('iatt', 'from: 2030-03-29, reported: 2030-03-26', 'from: 2030-03-29, reported: 2030-03-30', 'no written report to the AO'),
    'a slip of a watched item with no report': ('iatt', "        - { poam: POAM-2028-004, field: milestone 1, from: 2030-03-29, reported: 2030-03-26, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md, withdrawn: 2030-05-31 }\n", '', 'no written report to the AO'),
    'a watched item not in the POA&M': ('iatt', '{ poam: POAM-2028-005, completion_at_decision', '{ poam: POAM-2028-099, completion_at_decision', 'not in the POA&M'),
    'a reopened condition with no earlier closure': ('iatt', 'closure_withdrawn: 2029-02-28, ', '', 'a reopened condition names'),
    'a reopened condition closed before it reopened': ('iatt', '    closed: 2030-08-30\n    ruling: { by: ATO-2030, result: Met with a note, carried_as: A11', '    closed: 2030-01-31\n    ruling: { by: ATO-2030, result: Met with a note, carried_as: A11', 'so it is open, or closed after'),
    'a breach with no AO record that exists': ('iatt', f'        record: {D}\n    # The check holds', '        record: evidence/GV/GV-5/GV-5.7/GV-5.7.2/missing.md\n    # The check holds', 'a breach names its date'),
    # (12) Awaiting the AO. T5's notice and C8's request carry the cases.
    'awaiting the AO with a plan step not done': ('iatt', 'owner: Security Team, due: 2030-07-03, status: done, done: 2030-07-03, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md }', 'owner: Security Team, due: 2030-07-03, status: open }', 'every plan step done'),
    'awaiting the AO, sent after the clock': ('iatt', 'awaiting_ao: { sent: 2030-07-03, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md', 'awaiting_ao: { sent: 2099-07-03, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md', 'the date sent, on or before the clock'),
    'awaiting the AO with no record sent': ('iatt', 'awaiting_ao: { sent: 2030-07-03, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md', 'awaiting_ao: { sent: 2030-07-03, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/missing.md', 'the record sent, which exists'),
    'awaiting the AO past its answer window': ('iatt', 'testing under Amendment 1 while the SCA\'s written concurrence is not on file", answer_due: 2030-08-31', 'testing under Amendment 1 while the SCA\'s written concurrence is not on file", answer_due: 2030-07-31', 'so record it'),
    'awaiting the AO with an answer due after the end': ('iatt', 'testing under Amendment 1 while the SCA\'s written concurrence is not on file", answer_due: 2030-08-31', 'testing under Amendment 1 while the SCA\'s written concurrence is not on file", answer_due: 2030-09-30', "the AO's answer falls due"),
    'a watched request with no record': ('iatt', '- { poam: POAM-2028-004, sent: 2030-07-03, asks: 2030-10-31, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md }', '- { poam: POAM-2028-004, sent: 2030-07-03, asks: 2030-10-31, record: evidence/GV/GV-5/GV-5.7/GV-5.7.3/missing.md }', 'request'),
    'a second breach while the authorization stands': (
        'iatt', '    breaches:\n', f'    breaches:\n      - {{ date: 2030-05-20, found_by: The government AO, term: A report, what: A late report, record: {D} }}\n', 'breaches recorded'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    paths = {k: os.path.join(tmp, f'{k}.yaml') for k in ORIG}

    def run(edits):
        for k, text in ORIG.items():
            open(paths[k], 'w', encoding='utf-8').write(edits.get(k, text))
        return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), paths['iatt'], paths['adj']], capture_output=True, text=True)

    for label, edits in (('the committed record', {}), ('the base of 2030-08-29', {'iatt': BASE})):
        r = run(edits)
        if r.returncode:
            failed.append(label)
            print(f'REJECTED: {label}\n{r.stdout}')
    START = dict(ORIG, iatt=BASE)
    for name, (target, old, new, says) in CASES.items():
        assert START[target].count(old) == 1, f'{name}: the case no longer matches {target}'
        r = run({**START, target: START[target].replace(old, new)})
        ok = r.returncode != 0 and says in r.stdout
        if not ok:
            failed.append(name)
        print(f"{'rejected' if ok else 'NOT REJECTED AS EXPECTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'the committed record passes and {len(CASES)} broken records are rejected')
