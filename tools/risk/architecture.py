"""Read the design risks held in KESTREL's risk register. AP-5.1.1 and AP-5.1.2.

A design risk is a register entry with an architecture block: a threat model finding the
design gate did not close by a mitigation in the design. check_architecture.py and
architecture_trend.py read the entries, the acceptance register, and the risk appetite
through these helpers, so both apply the same expiry and tolerance rules.
"""
import datetime as dt, json, os
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DISPOSITIONS = {'accepted', 'partially-mitigated', 'deferred'}


def register(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'register.yaml'), encoding='utf-8'))


def design_risks(reg):
    """The register's entries that carry an architecture block."""
    return [e for e in reg.get('risks') or [] if e.get('architecture')]


def acceptances():
    data = yaml.safe_load(open(os.path.join(HERE, 'acceptances.yaml'), encoding='utf-8'))
    return {a['id']: a for a in data['acceptances']}


def appetite():
    return yaml.safe_load(open(os.path.join(HERE, 'appetite.yaml'), encoding='utf-8'))


def clock():
    return dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def day(v):
    # DATE-PENDING is a date the board has yet to record, read as the clock's until then.
    if v == 'DATE-PENDING':
        return clock()
    return v if isinstance(v, dt.date) or v is None else dt.date.fromisoformat(str(v))


def closed_on(e):
    """The date the owner recorded the entry closed, or None while it is open."""
    if e.get('status') != 'closed':
        return None
    return max(day(u['date']) for u in e.get('updates') or [] if u.get('status') == 'closed')


def expiry(acc):
    """The acceptance's expiry, after its latest extension."""
    return max([day(acc['expires'])] + [day(x['expires']) for x in acc.get('extensions') or []])


def tier(app, rows):
    """The appetite tier the CCSD rows put a risk in: the strictest that holds any row."""
    for t in app['tiers']:
        if set(rows) & set(t['ccsd_rows']):
            return t
    return next(t for t in app['tiers'] if t['id'] == 'mission-data')


def beyond_tolerance(rating, rows, app):
    """True when the rating is outside the band the risk's tier lets the program carry."""
    return rating not in tier(app, rows or [])['carried']
