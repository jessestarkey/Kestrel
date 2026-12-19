"""Shared reading of the architecture risk register. AP-5.1.1 and AP-5.1.2.

check.py and trend.py read the register, the acceptance register, and the risk appetite
through these helpers, so both apply the same expiry and tolerance rules.
"""
import datetime as dt, json, os
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'register.yaml'), encoding='utf-8'))


def acceptances():
    data = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8'))
    return {a['id']: a for a in data['acceptances']}


def appetite():
    return yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'appetite.yaml'), encoding='utf-8'))


def clock():
    return dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def day(v):
    return v if isinstance(v, dt.date) or v is None else dt.date.fromisoformat(str(v))


def expiry(acc):
    """The acceptance's expiry, after its latest extension."""
    dates = [day(acc['expires'])] + [day(x['expires']) for x in acc.get('extensions') or []]
    return max(dates)


def tier(app, rows):
    """The appetite tier the acceptance's CCSD rows put it in: the strictest that holds any row."""
    for t in app['tiers']:
        if set(rows) & set(t['ccsd_rows']):
            return t
    return next(t for t in app['tiers'] if t['id'] == 'mission-data')


def beyond_tolerance(acc, app):
    """True when the acceptance's rating is outside the band its tier lets the program carry."""
    return acc['rating'] not in tier(app, acc.get('ccsd_rows') or [])['carried']


def feed(entries, accs):
    """The rows the program risk register (RK-1.3) takes from this register."""
    out = []
    for e in entries:
        if e.get('closed'):
            continue
        acc = accs.get(e.get('acceptance')) or {}
        out.append({'source': f"Architecture risk {e['id']}", 'risk': acc.get('risk', e['rationale']), 'owner': e['owner'],
                    'rating': acc.get('rating', 'unscored'), 'treatment': e['disposition'], 'review_by': str(e['review_by']),
                    'reference': f"{e['threat_model']} {e['finding']}"})
    return out
