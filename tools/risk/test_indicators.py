"""Prove indicators.py vets each indicator by the register's rules and hands over only what it admits.

The bundle is a notional STIX 2.1 bundle built here, with documentation addresses and
domains only. Dates are set relative to a fixed day, so the result never depends on the
demo clock. Run from the repository root: python tools/risk/test_indicators.py
"""
import datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import indicators as I  # noqa: E402

REG = I.load_register()
CSSP = next(k for k, v in REG['vetting']['producers'].items() if v == 'cssp')
DC3 = next(k for k, v in REG['vetting']['producers'].items() if v == 'dc3-dibcs')
TODAY = datetime.date(2099, 6, 1)


def ts(days):
    return (TODAY + datetime.timedelta(days=days)).isoformat() + 'T00:00:00.000Z'


ATTACK = [{'kill_chain_name': 'mitre-attack', 'phase_name': 'command-and-control'}]


def ind(n, pattern, by=CSSP, conf=80, created=-10, until=30, chains=ATTACK, **extra):
    o = {'type': 'indicator', 'spec_version': '2.1', 'id': f'indicator--{n:08d}-0000-4000-8000-000000000000',
         'created_by_ref': by, 'created': ts(created), 'modified': ts(created), 'pattern': pattern,
         'pattern_type': 'stix', 'valid_from': ts(created)}
    if conf is not None:
        o['confidence'] = conf
    if until is not None:
        o['valid_until'] = ts(until)
    if chains:
        o['kill_chain_phases'] = chains
    o.update(extra)
    return o


CASES = {
    # name: (indicator, decision, a phrase its reasons must hold)
    'a sound CSSP address': (ind(1, "[ipv4-addr:value = '203.0.113.7']"), 'admit', None),
    'a DC3 domain tied to ISR targeting': (ind(2, "[domain-name:value = 'c2.example.com']", by=DC3, chains=[], labels=['isr']), 'admit', None),
    'an unknown producer': (ind(3, "[ipv4-addr:value = '203.0.113.8']", by='identity--00000000-0000-4000-8000-000000000000'), 'reject', 'producer'),
    'an expired indicator': (ind(4, "[ipv4-addr:value = '203.0.113.9']", until=-1), 'reject', 'expired'),
    'a stale indicator with no expiry': (ind(5, "[url:value = 'http://example.net/a']", created=-400, until=None), 'reject', 'older than'),
    'an observable KESTREL does not collect': (ind(6, "[email-addr:value = 'a@example.org']"), 'reject', 'email-addr'),
    'no confidence at all': (ind(7, "[ipv4-addr:value = '203.0.113.10']", conf=None), 'reject', 'confidence'),
    'confidence below the floor': (ind(8, "[ipv4-addr:value = '203.0.113.11']", conf=20), 'reject', 'confidence'),
    'a revoked indicator': (ind(9, "[ipv4-addr:value = '203.0.113.12']", revoked=True), 'reject', 'revoked'),
    'a list entry with high confidence': (ind(10, "[file:hashes.'SHA-256' = '" + '0' * 64 + "']", chains=[], conf=90), 'admit', 'drops by'),
    'a list entry with middling confidence': (ind(11, "[domain-name:value = 'bad.example.org']", chains=[], conf=70), 'analyst', 'analyst decides'),
    'a fresh indicator with no expiry': (ind(12, "[ipv4-addr:value = '203.0.113.13']", until=None), 'admit', 'expires in 30 days'),
}

bundle = {'type': 'bundle', 'id': 'bundle--00000000-0000-4000-8000-000000000001',
          'objects': [{'type': 'identity', 'spec_version': '2.1', 'id': CSSP, 'name': 'The CSSP'},
                      {'type': 'identity', 'spec_version': '2.1', 'id': DC3, 'name': 'DC3'}]
          + [c[0] for c in CASES.values()]}
decisions = {d['id']: d for d in I.vet(bundle, REG, TODAY)}
failed = []
for name, (o, want, phrase) in CASES.items():
    d = decisions[o['id']]
    ok = d['decision'] == want and (phrase is None or any(phrase in r for r in d['reasons']))
    print(f"{'ok' if ok else 'WRONG'}: {name} -> {d['decision']} {d['reasons']}")
    if not ok:
        failed.append(name)

# The hand-off carries only admitted indicators, each with its source, confidence, and expiry.
out = I.handoff(bundle, list(decisions.values()), ts(0))
sent = {o['id'] for o in out['objects'] if o['type'] == 'indicator'}
admitted = {o['id'] for o, want, _ in CASES.values() if want == 'admit'}
if sent != admitted:
    failed.append(f'the hand-off sent {len(sent)} indicators, not the {len(admitted)} admitted')
if I.carried(out, REG):
    failed.append(f'a sound hand-off was refused: {I.carried(out, REG)}')
lowered = next(o for o in out['objects'] if o['id'] == CASES['a list entry with high confidence'][0]['id'])
if lowered['confidence'] != 90 - REG['vetting']['confidence']['list_only']:
    failed.append('the hand-off did not carry the confidence vetting set')
if not any(o['type'] == 'identity' for o in out['objects']):
    failed.append('the hand-off left out the producers it names')
# A bundle in which an indicator lost its expiry or source is refused.
for field in ('valid_until', 'x_kestrel_source', 'confidence'):
    broken = {'objects': [dict(o) for o in out['objects']]}
    victim = next(o for o in broken['objects'] if o['type'] == 'indicator')
    del victim[field]
    if not I.carried(broken, REG):
        failed.append(f'a hand-off with no {field} was accepted')
if failed:
    sys.exit(f'{len(failed)} failures: {failed}')
print(f'{len(CASES)} indicators decided as the rules require, and the hand-off carries only the admitted ones')
