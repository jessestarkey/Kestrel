"""Tests for check_disposal.py and decommission.py. AI-9.8.1 to AI-9.8.3.

The committed registers must pass, and each broken copy must fail with the rule it
breaks. A notional decommission is then planned, verified, and recorded. Dates come from
the demo clock, never a fixed day.
Run from the repository root: python tools/ai/test_check_disposal.py
"""
import copy, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_disposal as c  # noqa: E402
import decommission as dc  # noqa: E402

REAL = c.load_all()


def row(d, a):
    return next(r for r in d['pol']['policy'] if r['asset'] == a)


def done(d, **over):
    rec = {'id': 'DEC-1', 'model': 'cloud-detection', 'decision': 'change record', 'opened': d['clock'],
           'assets': [], 'verification': list(d['pol']['record']['verification']), 'vendor_confirmation': None,
           'il6_acknowledgment': 'acknowledged', 'signed_by': [{'role': 'model owner'}, {'role': 'ISSO'}],
           'completed': d['clock']}
    rec.update(over)
    d['records']['cloud-detection']['lifecycle'] = 'retired'
    d['pol']['records'].append(rec)


CASES = {
    'an asset class left out': (lambda d: d['pol']['policy'].remove(row(d, 'embeddings')), 'no disposal method for embeddings'),
    'a method the DMP lacks': (lambda d: row(d, 'weights').update(cui='shred-later'), 'is not a DMP disposition method'),
    'the onboard copy only deleted': (lambda d: row(d, 'weights').update(aircraft_method='delete'), 'zeroized'),
    'logs cut short': (lambda d: row(d, 'inference logs').update(kept_while='Until the model retires'), 'never shortens'),
    'the AI-BOM deleted': (lambda d: row(d, 'sbom').update(cui='delete'), 'archived with the certification evidence'),
    'a clause the library lacks': (lambda d: d['pol']['vendor'].update(clause='KC-00'), 'not a deletion confirmation clause'),
    'no confirmation period': (lambda d: d['pol']['vendor'].update(confirmation='The provider confirms deletion'), 'stated period'),
    'the IL6 enclave not told': (lambda d: d['pol']['vendor'].pop('il6'), 'IL6 enclave'),
    'a model with no list': (lambda d: d['records']['person-detection'].pop('disposal'), 'carries no disposal asset list'),
    'a resting place left off': (lambda d: d['records']['onboard-detection']['disposal']['weights'].remove('aircraft'), 'which its list does not name'),
    'a place the register lacks': (lambda d: d['records']['cloud-detection']['disposal']['weights'].append('a-thumb-drive'), 'does not hold'),
    'a hosted model with weights': (lambda d: d['records']['foundation']['disposal']['weights'].append('registry-filestore'), 'holds no weights'),
    'a hosted model with no clause': (lambda d: d['records']['embedding']['disposal'].pop('vendor_confirmation'), 'vendor deletion clause'),
    'an unknown index': (lambda d: d['records']['embedding']['disposal']['embeddings'].append('no-index'), 'is not a retrieval index'),
    'an unknown log store': (lambda d: d['records']['foundation']['disposal']['logs'].append('debug-dumps'), 'is not a serving-path record'),
    'no credentials named': (lambda d: d['records']['cloud-detection']['disposal'].update(credentials=[]), 'names its credentials'),
    'a review after the clock': (lambda d: d['records']['cloud-detection']['disposal'].update(reviewed=d['clock'] + dt.timedelta(days=1)), 'annual review date'),
    'a record for a model still fielded': (lambda d: (done(d), d['records']['cloud-detection'].update(lifecycle='fielded')), 'is not retired'),
    'a record missing a field': (lambda d: (done(d), d['pol']['records'][0].pop('assets')), 'lacks assets'),
    'a record not fully verified': (lambda d: done(d, verification=['storage scan']), 'every review'),
    'a record the ISSO did not sign': (lambda d: done(d, signed_by=[{'role': 'model owner'}]), 'signed by the model owner and the ISSO'),
    'a record completed after the clock': (lambda d: done(d, completed=d['clock'] + dt.timedelta(days=1)), 'after the clock'),
    'no AISP pointer': (lambda d: d.update(aisp=d['aisp'].replace('tools/ai/disposal.yaml', 'x')), '(6)'),
    'hygiene blind to decommissions': (lambda d: d.update(hygiene=d['hygiene'].replace('def decommissioned', 'def other')), 'hygiene report'),
}


def main():
    errs = c.check(REAL)
    assert not errs, errs
    ok = copy.deepcopy(REAL)
    done(ok)
    assert not c.check(ok), c.check(ok)
    for name, (break_it, want) in CASES.items():
        d = copy.deepcopy(REAL)
        break_it(d)
        got = c.check(d)
        assert any(want in e for e in got), f'{name}: wanted "{want}", got {got}'
    recs, pol = REAL['records'], REAL['pol']
    # The plan covers every resting place, zeroizes the aircraft copy last among weights, and keeps logs.
    steps = dc.plan('onboard-detection', recs, pol)
    targets = [s['target'] for s in steps if s['asset'] == 'weights']
    assert set(targets) == set(recs['onboard-detection']['disposal']['weights']) and targets[-1] == 'aircraft', targets
    assert next(s for s in steps if s['target'] == 'aircraft')['method'] == 'zeroize'
    assert all(s['method'] == 'kept' for s in steps if s['asset'] in ('inference logs', 'sbom'))
    assert any(s['asset'] == 'keys' and s['method'] == 'zeroize' for s in steps), steps
    # A hosted model's plan ends with the provider's confirmation, and one with an IL6 baseline with the notice.
    assert any(s['asset'] == 'vendor' and 'KC-91' in s['by'] for s in dc.plan('foundation', recs, pol))
    assert any(s['asset'] == 'il6' for s in dc.plan('cloud-detection', recs, pol))
    r2 = copy.deepcopy(recs)
    r2['cloud-detection'].pop('disposal')
    try:
        dc.plan('cloud-detection', r2, pol)
        raise AssertionError('a model with no disposal list cannot be planned')
    except ValueError:
        pass
    # Verification: a survivor or a missing review fails, and a clean sweep passes.
    full = {'performed': list(pol['record']['verification'])}
    assert dc.verify('cloud-detection', recs, full) == []
    assert dc.verify('cloud-detection', recs, dict(full, locations=['registry-immutable-copy']))
    assert dc.verify('embedding', recs, dict(full, indexes=['report-index']))
    assert dc.verify('cloud-detection', recs, dict(full, keys=['kv-ml-prod/cloud-detection-v3']))
    assert dc.verify('cloud-detection', recs, {'performed': ['storage scan']})
    # The record waits on a clean verification, the provider's confirmation, and the IL6 acknowledgment.
    clean = {'performed': full['performed'], 'survivors': []}
    assert dc.record('cloud-detection', recs, pol, dict(clean, survivors=['x']), 'chg')[0] is None
    assert dc.record('cloud-detection', recs, pol, clean, 'chg')[0] is None
    rec, why = dc.record('cloud-detection', recs, pol, clean, 'chg', acknowledgment='ack')
    assert rec and not why and rec['registry_status'] == 'retired' and rec['signed_by'] == [], (rec, why)
    assert dc.record('foundation', recs, pol, clean, 'chg')[0] is None
    assert dc.record('foundation', recs, pol, clean, 'chg', confirmation='letter')[0]
    print(f'Model disposal tests: the registers pass, {len(CASES)} broken copies fail as they should, '
          'and a decommission plans, verifies, and records as it should')


if __name__ == '__main__':
    main()
