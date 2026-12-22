"""Prove infra/response/evidence.py hashes a capture, chains its custody record, and finds
every kind of tampering. RS-2.3.3 and RS-2.3.4.

Run from the repository root: python infra/response/test_evidence.py
"""
import copy, datetime, hashlib, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import evidence  # noqa: E402

T = datetime.datetime(2099, 1, 5, 12, 0, tzinfo=datetime.timezone.utc)
tmp = tempfile.mkdtemp()
try:
    cap = os.path.join(tmp, 'memory.raw')
    open(cap, 'wb').write(os.urandom(3 << 20))
    digest = evidence.sha384_file(cap)
    assert digest == hashlib.sha384(open(cap, 'rb').read()).hexdigest(), 'the chunked hash matches a whole-file hash'
finally:
    shutil.rmtree(tmp, ignore_errors=True)

base = {'item': 'EV-2099-0001', 'incident': 'INC-2099-4242', 'actor': 'priya.raman@kestrel.mil', 'location': 'captures/INC-2099-4242/EV-2099-0001'}
chain = [evidence.append([], {**base, 'event': 'collect', 'sha384': digest}, T)]
chain.append(evidence.append(chain, {**base, 'event': 'copy', 'reason': 'Working copy for memory analysis', 'location': 'working/INC-2099-4242/EV-2099-0001'}, T))
chain.append(evidence.append(chain, {**base, 'event': 'hold', 'actor': 'marcus.oyelaran@kestrel.mil', 'reason': 'Program counsel placed a litigation hold'}, T))
assert evidence.verify(chain, digest) == [], evidence.verify(chain, digest)

# Every refusal at write.
refused = {
    'a chain that starts with a copy': ([], {**base, 'event': 'copy', 'reason': 'x'}),
    'a collection with no hash': ([], {**base, 'event': 'collect'}),
    'an event the record does not know': (chain, {**base, 'event': 'destroy', 'reason': 'x'}),
    'a handling with no reason': (chain, {**base, 'event': 'access'}),
    'an entry with no actor': (chain, {**base, 'event': 'access', 'reason': 'x', 'actor': ''}),
    'an item outside the identifier scheme': ([], {**base, 'item': 'capture-1', 'event': 'collect', 'sha384': digest}),
    'another item\'s chain': (chain, {**base, 'item': 'EV-2099-0002', 'event': 'access', 'reason': 'x'}),
}
for name, (c, ev) in refused.items():
    try:
        evidence.append(c, ev, T)
    except ValueError:
        continue
    raise AssertionError(f'{name}: append accepted it')

# Every kind of tampering after the fact.
def broken(fn):
    c = copy.deepcopy(chain)
    fn(c)
    return evidence.verify(c, digest)

assert broken(lambda c: c.pop(1)), 'a removed entry'
assert broken(lambda c: c.__setitem__(slice(1, 3), [c[2], c[1]])), 'a reordered entry'
assert broken(lambda c: c[1].__setitem__('actor', 'someone.else@kestrel.mil')), 'an edited entry'
assert broken(lambda c: c[0].__setitem__('event', 'access')), 'a chain with no collection'
assert evidence.verify(chain, '0' * 96), 'a capture whose hash changed'

# Locks extend from closure by class, and a DC3 report holds at least 90 days.
closed = datetime.date(2099, 3, 1)
assert evidence.lock_until('severity-high', closed) == datetime.date(2102, 3, 1)
assert evidence.lock_until('severity-low', closed) == datetime.date(2100, 3, 1)
assert evidence.lock_until('reported-dc3', closed, datetime.date(2099, 2, 1)) == datetime.date(2102, 3, 1)
try:
    evidence.lock_until('custody', closed)
    raise AssertionError('the custody record has no fixed lock')
except ValueError:
    pass

# The rendered policy grants no forbidden action and keeps each grant to its prefixes.
policy = evidence.bucket_policy()
for st in policy['Statement']:
    assert not set(st['Action']) & set(evidence.REG['forbidden_actions']), st['Sid']
    if st['Action'] != ['s3:ListBucket']:
        assert all('/' in r.split(':::')[1] for r in st['Resource']), f"{st['Sid']}: reaches the whole bucket"
ws = [s for s in policy['Statement'] if s['Sid'] == 'forensic-workstation'][0]
assert not any('captures/' in r for r in ws['Resource']), 'the workstation reaches originals'
print('the custody record chains, refuses 7 bad entries, catches 5 kinds of tampering, and the policy holds')
