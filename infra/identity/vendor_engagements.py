"""Decide which vendor accounts' engagements have ended. ID-4.7.4, under AMP Section 12.

end-vendor-engagement.yml passes the enabled vendor accounts from Active Directory and
each one's support case from Jira Service Management. An account's engagement has ended,
and its access is removed, when any of these holds:
  (1) the service desk named it, because its case just closed
  (2) its account has no support case, or the case cannot be found
  (3) its case is resolved or closed
  (4) its request's approved window has ended
  (5) its account has expired

Missing or unreadable data ends the engagement, since access that cannot be tied to an
open case is not kept.

Each case is either {status_category, window_end} or the issue as Jira's REST API returns
it, with the window in the field input's window_field names.

Usage: python vendor_engagements.py input.json   (prints a JSON list of decisions)
"""
import datetime as dt, json, sys


def when(text):
    """A timestamp as naive UTC, from ISO 8601 or Jira's form with a +hhmm offset."""
    t = dt.datetime.fromisoformat(text)
    return t.astimezone(dt.timezone.utc).replace(tzinfo=None) if t.tzinfo else t


def normalize(case, window_field):
    """A case as Jira's REST API returns it, reduced to its status category and window."""
    if case is None or 'fields' not in case:
        return case
    f = case['fields'] or {}
    return {'status_category': ((f.get('status') or {}).get('statusCategory') or {}).get('key', ''),
            'window_end': f.get(window_field)}


def ended(accounts, cases, now, only=None, window_field='window_end'):
    """Return [{sam, case, reason}] for every account whose engagement has ended."""
    out = []
    for a in accounts:
        sam, key = a.get('sam'), a.get('case')
        case = normalize(cases.get(key), window_field) if key else None
        reason = None
        if only and sam == only:
            reason = 'its case closed'
        elif not key or case is None:
            reason = 'no open support case can be found for it'
        elif str(case.get('status_category', '')).lower() == 'done':
            reason = 'its case is resolved or closed'
        elif not case.get('window_end') or when(case['window_end']) <= now:
            reason = 'its approved window has ended'
        elif not a.get('expires') or when(a['expires']) <= now:
            reason = 'its account has expired'
        if reason:
            out.append({'sam': sam, 'case': key, 'reason': reason})
    return out


if __name__ == '__main__':
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    now = when(data['now'])
    print(json.dumps(ended(data.get('accounts') or [], data.get('cases') or {}, now, data.get('only') or None,
                           data.get('window_field') or 'window_end')))
