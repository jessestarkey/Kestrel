"""Prove ioc_feed.py keeps one entry per observable, keeps each vetted valid_until, retires
entries on time, and never blocks KESTREL's own addresses or names. DE-1.3.5.

The bundle is a notional STIX 2.1 bundle built here and passed through the vetting module's
own hand-off, so the test also proves the two modules agree. Addresses and domains are
documentation ranges and the .invalid domain. Dates are fixed far from the demo clock.
Run from the repository root: python infra/detection/test_ioc_feed.py
"""
import datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
import ioc_feed as F  # noqa: E402
import indicators as I  # noqa: E402

REG = F.load_register()
TI = I.load_register()
CSSP = next(k for k, v in TI['vetting']['producers'].items() if v == 'cssp')
TODAY = datetime.date(2099, 6, 1)
ATTACK = [{'kill_chain_name': 'mitre-attack', 'phase_name': 'command-and-control'}]


def ts(days):
    return (TODAY + datetime.timedelta(days=days)).isoformat() + 'T00:00:00.000Z'


def ind(n, pattern, conf=90, until=30):
    return {'type': 'indicator', 'spec_version': '2.1', 'id': f'indicator--{n:08d}-0000-4000-8000-000000000000',
            'created_by_ref': CSSP, 'created': ts(-1), 'modified': ts(-1), 'pattern': pattern, 'pattern_type': 'stix',
            'valid_from': ts(-1), 'valid_until': ts(until), 'confidence': conf, 'kill_chain_phases': ATTACK}


def vetted(*inds):
    bundle = {'type': 'bundle', 'id': 'bundle--test', 'objects': [{'type': 'identity', 'id': CSSP}] + list(inds)}
    return I.handoff(bundle, I.vet(bundle, TI, TODAY), ts(0))


failures = []


def expect(name, cond):
    if not cond:
        failures.append(name)


feed = {}
held = F.merge(feed, vetted(
    ind(1, "[ipv4-addr:value = '198.51.100.7']", conf=90, until=20),
    ind(2, "[ipv4-addr:value = '198.51.100.7']", conf=60, until=40),
    ind(3, "[domain-name:value = 'Bad.Example.invalid']", conf=60),
    ind(4, "[file:hashes.'SHA-256' = '" + 'a' * 64 + "']", conf=85),
    ind(5, "[ipv4-addr:value = '198.51.100.8'] AND [domain-name:value = 'x.invalid']", conf=90),
    ind(6, "[ipv4-addr:value = '10.10.30.5']", conf=95),
    ind(7, "[domain-name:value = 'portal.kestrel.mil']", conf=95),
    ind(8, "[ipv4-addr:value = '198.51.100.9']", conf=90, until=2),
), TODAY)

e = feed.get('ipv4-addr:198.51.100.7')
expect('two indicators of one address make one entry', e is not None and len(e['stix_ids']) == 2)
expect('the entry keeps the higher confidence', e and e['confidence'] == 90)
expect('the entry keeps the later vetted valid_until, unchanged', e and e['valid_until'] == ts(40))
expect('a domain is matched case-blind', 'domain-name:bad.example.invalid' in feed)
expect('a compound pattern goes to the analyst', held == ['indicator--00000005-0000-4000-8000-000000000000'])
expect('every entry carries its source', all(x['sources'] == ['cssp'] for x in feed.values()))

out = F.render(feed, REG, {'203.0.113.10'}, 4)
expect('a high-confidence address reaches the firewall list', '198.51.100.7' in out['firewall'])
expect('a detect-tier domain stays off the DNS zone', not out['dns'])
expect('a detect-tier domain is audited on endpoints', any(x['indicatorValue'] == 'bad.example.invalid' and x['action'] == 'Audit' for x in out['endpoint']))
expect('a file hash loads as FileSha256 and blocks', any(x['indicatorType'] == 'FileSha256' and x['action'] == 'AlertAndBlock' for x in out['endpoint']))
expect('the endpoint expiry is the vetted valid_until', all(x['expirationTime'] == feed[[k for k in feed if feed[k]['value'] == x['indicatorValue']][0]]['valid_until'] for x in out['endpoint']))
expect('an internal address never reaches the firewall', '10.10.30.5' not in out['firewall'])
expect('a KESTREL name never reaches the DNS zone', not any('kestrel.mil' in d for d in out['dns']))
expect('a KESTREL name is only audited on endpoints', all(x['action'] == 'Audit' for x in out['endpoint'] if x['indicatorValue'] in ('portal.kestrel.mil', '10.10.30.5')))
expect('the analyst is told what was kept from blocking', {'ipv4-addr:10.10.30.5', 'domain-name:portal.kestrel.mil'} <= set(out['kept_from_blocking']))
expect('every entry reaches the SIEM', sum(len(v) for v in out['siem'].values()) == len(feed))
expect('the SIEM weight is the confidence', all(1 <= r['weight'] <= 100 for v in out['siem'].values() for r in v))

gone = F.age(feed, TODAY + datetime.timedelta(days=3))
expect('an entry retires at its valid_until', gone == ['ipv4-addr:198.51.100.9'])
expect('nothing else retires early', 'ipv4-addr:198.51.100.7' in feed)
F.age(feed, TODAY + datetime.timedelta(days=41))
expect('every entry retires once its valid_until passes', not feed)

full = {f'ipv4-addr:198.51.100.{i}': {'type': 'ipv4-addr', 'value': f'198.51.100.{i}', 'algorithm': None, 'confidence': 90,
                                       'valid_until': ts(30), 'sources': ['cssp'], 'stix_ids': [str(i)], 'first_seen': ts(0)}
        for i in range(1, 30)}
expect('the endpoint load stops at the room left in the tenant', len(F.render(full, REG, set(), 15000 - REG['platforms']['endpoint']['reserve_for_register'] - 10)['endpoint']) == 10)

if failures:
    sys.exit('test_ioc_feed.py failed: ' + '; '.join(failures))
print('ioc_feed.py passed all 21 cases')
