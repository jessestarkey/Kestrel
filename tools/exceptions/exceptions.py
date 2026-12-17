"""Read every policy exception KESTREL holds. GV-2.2.1 and GV-2.2.2.

register.yaml beside this file indexes the tool registers that keep their own exceptions,
and holds the exceptions no tool register does. entries() reads both into one common
form, which check.py holds to the common rules and wiki.py lists on the Policy Exception
Register page.
"""
import datetime as dt
import fnmatch
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
import acceptances as A  # noqa: E402

COMMON = ('id', 'reason', 'compensating', 'approver', 'approved', 'ends', 'owner', 'renewals')


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'register.yaml'), encoding='utf-8'))


def day(v):
    if v is None or v == '':
        return None
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def resolve(doc, path):
    """The dicts at a dotted path. '*' walks a mapping's values and '[]' a list's items."""
    found = [doc]
    for part in path.split('.'):
        nxt = []
        for node in found:
            many = part.endswith('[]')
            key = part[:-2] if many else part
            if key == '*' and isinstance(node, dict):
                vals = list(node.values())
            elif key == '' and isinstance(node, list):
                vals = [node]
            elif isinstance(node, dict) and key in node:
                vals = [node[key]]
            else:
                vals = []
            for v in vals:
                if many and isinstance(v, list):
                    nxt.extend(v)
                elif v is not None:
                    nxt.append(v)
        found = nxt
    out = []
    for f in found:
        out.extend(f if isinstance(f, list) else [f])
    return [e for e in out if isinstance(e, dict)]


def present(doc, path):
    """Whether the path exists in the document, even as an empty list."""
    node = doc
    for part in path.split('.'):
        if part == '*':
            return isinstance(node, dict)
        if not isinstance(node, dict) or part not in node:
            return False
        node = node[part]
    return True


def field(entry, spec):
    if spec is None:
        return None
    if str(spec).startswith('='):
        return spec[1:]
    return entry.get(spec)


def entries(reg, acc_path=None):
    """Every exception, as dicts with the common fields plus register, title, outcome, and active."""
    accs = {a['id']: a for a in A.load(acc_path).get('acceptances') or []}
    out = []
    for r in reg.get('registers') or []:
        doc = yaml.safe_load(open(os.path.join(ROOT, r['file']), encoding='utf-8'))
        for e in resolve(doc, r['path']):
            x = {k: field(e, r['fields'].get(k)) for k in COMMON}
            x['owner'] = x['owner'] or r.get('owner')
            x['renewals'] = x['renewals'] or 0
            if r.get('ends_from'):
                acc = accs.get(e.get(r['ends_from']))
                x['ends'] = A.expires_on(acc) if acc else None
                x['approved'] = x['approved'] or (acc or {}).get('decided')
            x.update(register=r['id'], title=r['title'], outcome=r['outcome'], file=r['file'],
                     max_days=r.get('max_days'), unmapped=[k for k in ('reason', 'compensating') if k not in r['fields']],
                     active=bool(e.get(r['active_field'], True)) if r.get('active_field') else True)
            out.append(x)
    for e in reg.get('exceptions') or []:
        acc = accs.get(e.get('acceptance'))
        out.append({'id': e.get('id'), 'reason': e.get('reason'), 'compensating': e.get('compensating'),
                    'approver': e.get('acceptance'), 'approved': e.get('approved'), 'ends': e.get('ends'),
                    'owner': e.get('owner'), 'renewals': e.get('renewals') or 0, 'register': 'policy',
                    'title': 'Policy exceptions', 'outcome': 'GV-2.2', 'file': 'tools/exceptions/register.yaml',
                    'max_days': None, 'unmapped': [], 'active': e.get('status') == 'granted', 'entry': e, 'acceptance': acc})
    return out


def matches(listed, f, path):
    return any(fnmatch.fnmatch(f, x['file']) and x['path'] == path for x in listed)
