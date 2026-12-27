"""Prove package.py holds the ATO package plan and the adjudication log to their rules.
GV-5.7.1 and GV-5.7.2.

Each case copies the records in memory, breaks one thing, and expects the check to name
the rule. A packaged artifact is built in a temporary directory, so the superseded case
never touches the repository. Dates are built from 2099 or from the clock.
Run from the repository root: python tools/authorization/test_package.py
"""
import datetime as dt, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import package as P  # noqa: E402

base = P.sources()
# The committed records hold dates up to the submission and the AO's deferral, so the
# check runs at the latest of the clock and those dates, never at today's date.
sub0 = base['package']['submission']
ato0 = next(d for d in base['adjudication']['decisions'] if d['id'] == 'ATO-2029')
base['clock'] = max(base['clock'], P.day(sub0.get('submitted')) or base['clock'], P.day(ato0.get('decided')) or base['clock'])
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def fresh():
    s = json.loads(json.dumps({k: v for k, v in base.items() if k not in ('granted', 'targets', 'clock')}, default=str))
    s.update(granted=set(base['granted']), targets=dict(base['targets']), clock=base['clock'])
    return s


def art(s, i):
    return next(a for a in s['package']['artifacts'] if a['id'] == i)


def dec(s, i):
    return next(d for d in s['adjudication']['decisions'] if d['id'] == i)


expect('the committed records pass', P.check(base) == [])

# A packaged artifact whose source has not changed passes, and one that has is superseded.
tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, 'docs'))
    open(os.path.join(tmp, 'docs', 'plan.md'), 'w', encoding='utf-8').write('version one\n')
    s = fresh()
    s['root'] = tmp
    # Supersession is checked while the package is packaged and not yet submitted.
    s['package']['artifacts'] = [art(s, 'ssp')]
    s['package']['submission'].update(status='packaged')
    art(s, 'ssp').update(source=['docs/plan.md'], packaged={'date': '2099-06-01', 'digests': {'docs/plan.md': P.digest('docs/plan.md', tmp)}})
    expect('an unchanged packaged artifact passes', not any(e.startswith('(4)') for e in P.check(s)))
    open(os.path.join(tmp, 'docs', 'plan.md'), 'w', encoding='utf-8').write('version two\n')
    expect('rejected: an artifact changed after it was packaged', any(e.startswith('(4) ssp is superseded') for e in P.check(s)))
    open(os.path.join(tmp, 'docs', 'plan.md'), 'w', encoding='utf-8', newline='\r\n').write('version one\n')
    expect('a line ending change alone does not supersede an artifact', not any(e.startswith('(4)') for e in P.check(s)))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

ahead = (base['clock'] + dt.timedelta(days=30)).isoformat()
past = (base['clock'] - dt.timedelta(days=30)).isoformat()


CASES = []


def case(name, change, rule):
    CASES.append(name)
    s = fresh()
    change(s)
    expect(f'rejected: {name}', any(e.startswith(rule) for e in P.check(s)))


case('a requirement no artifact answers', lambda s: [a['answers'].remove('R13') for a in s['package']['artifacts'] if 'R13' in a['answers']], '(1)')
case('an artifact answering a requirement the AO did not state', lambda s: art(s, 'ssp')['answers'].append('R99'), '(1)')
case('an artifact whose source does not exist', lambda s: art(s, 'ccsd')['source'].append('docs/no-such-file.md'), '(2)')
case('an artifact produced by no outcome in the SIP', lambda s: art(s, 'pia').update(produced_by='ZZ-9.9'), '(2)')
case('an artifact ready before its producing outcome is done', lambda s: art(s, 'rar').update(ready_by='2029-05-01'), '(2)')
case('an artifact ready only on the submission day', lambda s: art(s, 'attestation').update(ready_by=s['package']['submission']['planned']), '(3)')
case('a submission too close to the decision',
     lambda s: s['package']['submission'].update(planned=str(dt.date.fromisoformat(str(s['package']['submission']['decision'])) - dt.timedelta(days=7))), '(3)')
case('a decision date the authorization record does not carry', lambda s: s['package']['submission'].update(decision='2029-07-31'), '(3)')
case('a SAR ready later than the assessment is due', lambda s: art(s, 'sar').update(ready_by='2029-06-05'), '(3)')
case('a submitted package with an artifact not packaged', lambda s: art(s, 'sctm').pop('packaged'), '(4)')
case('a packaged artifact with no digest for its source', lambda s: art(s, 'sctm').update(packaged={'date': '2099-06-01', 'digests': {}}), '(4)')
case('a decision with an unknown status', lambda s: dec(s, 'ATO-2029').update(status='approved'), '(5)')
case('a determined decision with no terms', lambda s: dec(s, 'IATT-2028').pop('terms'), '(5)')
case('a decision submitted after the clock', lambda s: dec(s, 'IATT-2028').update(submitted=ahead), '(5)')
case('an RFI that names no question', lambda s: dec(s, 'ATO-2029')['rfis'].append({'id': 'RFI-2099-001', 'from': 'The SCA', 'received': past}), '(6)')
case('an RFI answered with no answer filed',
     lambda s: dec(s, 'ATO-2029')['rfis'].append({'id': 'RFI-2099-002', 'from': 'The SCA', 'received': past, 'question': 'Q', 'answered': past}), '(6)')
case('an RFI open past the response time',
     lambda s: dec(s, 'ATO-2029')['rfis'].append({'id': 'RFI-2099-003', 'from': 'The government AO', 'received': past, 'question': 'Q'}), '(6)')
case('an interim authorization to test that differs from its record', lambda s: dec(s, 'IATT-2028').update(ends='2099-12-31'), '(7)')
case('an ATO entry under review while the package is not submitted', lambda s: s['package']['submission'].update(status='planned'), '(7)')
case('an ATO entry not submitted expecting another decision date',
     lambda s: [s['package']['submission'].update(status='planned'), dec(s, 'ATO-2029').update(status='not submitted', expected='2099-06-30')], '(7)')
case('a submitted package the ATO entry does not show submitted that day', lambda s: dec(s, 'ATO-2029').update(submitted='2030-04-16'), '(7)')
case('a passed planned date with no slipped record',
     lambda s: [s['package']['submission'].update(status='planned', planned=past), s['package']['submission'].pop('slipped')], '(10)')
case('a passed replanned date recorded only as the first slip', lambda s: s['package']['submission'].update(status='planned', planned=past), '(10)')
case('a submission after the planned date', lambda s: s['package']['submission'].update(submitted='2030-04-16'), '(11)')
case('a submission after the clock', lambda s: s['package']['submission'].update(submitted=ahead), '(11)')
case('a submitted package with no manifest', lambda s: s['package']['submission'].update(manifest='evidence/GV/GV-5/GV-5.8/GV-5.8.3/none.yaml'), '(11)')
case('a manifest digest other than the one recorded at packaging',
     lambda s: art(s, 'sctm')['packaged']['digests'].update({'docs/05-sctm/index.md': '0' * 64}), '(11)')
case('an artifact packaged after the submission', lambda s: art(s, 'pia')['packaged'].update(date='2030-04-16'), '(11)')
case('an attestation packaged before the last artifact', lambda s: art(s, 'attestation')['packaged'].update(date='2030-04-09'), '(11)')
case('a known gap the attestation does not name', lambda s: s['package']['submission']['known_gaps'].append({'id': 'GAP-2099-01', 'text': 'T', 'short': ['R3']}), '(11)')
case('a known gap that leaves nothing short', lambda s: s['package']['submission']['known_gaps'][0].update(short=['R99']), '(11)')
case('a slip replanned on a request still under review', lambda s: dec(s, 'IATT-2028-EXT').update(status='under review'), '(10)')
case('a slip replanned before the AO decided the request', lambda s: s['package']['submission']['slipped'].update(replanned='2029-07-01'), '(10)')
case('an extension the log does not show granted to the same end', lambda s: dec(s, 'IATT-2028-EXT').update(ends='2030-06-30'), '(7)')
case('a slipped record with no reason', lambda s: s['package']['submission']['slipped'].update(reason=None), '(10)')
case('a slip recorded after the clock', lambda s: s['package']['submission']['slipped'].update(recorded=ahead), '(10)')
case('a slip waiting on an outcome not in the SIP', lambda s: s['package']['submission']['slipped'].update(waiting_on=['ZZ-9.9']), '(10)')
case('a slip naming an extension request not in the log', lambda s: s['package']['submission']['slipped'].update(extension_request='IATT-2099-EXT'), '(10)')
case('an inherited acceptance of a provider the calendar does not leverage', lambda s: dec(s, 'IATT-2028')['inherited_accepted'].append('nobody'), '(8)')
case('a deferred decision with no addendum due', lambda s: dec(s, 'ATO-2029').pop('addendum_due'), '(5)')
case('a deferred decision whose addendum falls due after the new decision date', lambda s: dec(s, 'ATO-2029').update(addendum_due='2030-09-30'), '(5)')
case('a deferred decision whose record does not exist', lambda s: dec(s, 'ATO-2029').update(decision_record='evidence/GV/GV-5/GV-5.7/GV-5.7.2/none.md'), '(5)')
case('an authorization record that does not carry the deferred decision date', lambda s: s['iatt']['decision'].update(ato_decision='2030-05-31'), '(3)')
case('a residual risk that is not a granted acceptance', lambda s: dec(s, 'IATT-2028')['residual_risk'].append('ACC-2099-999'), '(8)')

s = fresh()
dec(s, 'ATO-2029')['rfis'].append({'id': 'RFI-2099-004', 'from': 'The SCA', 'received': base['clock'].isoformat(), 'question': 'Q'})
expect('an RFI received today and still open passes', not any(e.startswith('(6)') for e in P.check(s)))

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print(f'the package plan and adjudication log held and {len(CASES)} broken copies were rejected')
