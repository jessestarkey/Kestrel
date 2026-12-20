"""The enforcement point client every KESTREL application and job uses. DA-1.2.3.

decide() asks the decision service on the caller's own side of the circuit for one
request, and returns the decision only when the service answered with an explicit allow.
A timeout, a refused connection, an error status, a body that is not JSON, or an answer
without "allow": true is a deny, so the enforcement point fails closed (DMP Section 1).
The decision's obligations are returned with an allow, and the caller must carry them out,
such as flagging a record whose provenance is unverified.

Each side's address comes from KESTREL_PDP_URL: the in-cluster service in a cluster, and
the loopback listener on a data center application host. There is no fallback to the
other side, since a call across the circuit would make one side's decisions depend on it.

Use: from pep import decide
     d = decide(subject, labels, 'read')
     if not d['allow']: refuse
"""
import json, os, urllib.error, urllib.request

PATH = '/v1/data/kestrel/data_access/decision'
FLOW_PATH = '/v1/data/kestrel/data_flow/decision'
TIMEOUT_S = 0.25


def _deny(reason):
    return {'allow': False, 'reasons': [reason], 'obligations': []}


def _ask(url, body, timeout):
    req = urllib.request.Request(url, data=json.dumps({'input': body}).encode(), method='POST',
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status != 200:
            raise ValueError(f'status {r.status}')
        return json.loads(r.read())


def decide(subject, labels, action, environment=None, base=None, timeout=TIMEOUT_S):
    """The decision for one request, or a deny if the service gives no explicit allow."""
    base = base or os.environ.get('KESTREL_PDP_URL')
    if not base:
        return _deny('no decision service is configured on this side')
    body = {'subject': subject, 'resource': {'labels': labels}, 'action': action}
    if environment:
        body['environment'] = environment
    try:
        result = _ask(base.rstrip('/') + PATH, body, timeout).get('result')
    except (OSError, ValueError, urllib.error.URLError) as e:
        return _deny(f'the decision service did not answer: {e}')
    if not isinstance(result, dict) or result.get('allow') is not True:
        reasons = result.get('reasons') if isinstance(result, dict) else None
        return _deny('; '.join(reasons) if reasons else 'the decision service returned no allow')
    return {'allow': True, 'reasons': [], 'obligations': list(result.get('obligations') or [])}


def flow(subject, records, to, prefix='', aggregate=False, base=None, timeout=TIMEOUT_S):
    """allow, review, or deny for a move between zones (DA-1.2.6). Anything else is deny."""
    base = base or os.environ.get('KESTREL_PDP_URL')
    if not base:
        return 'deny'
    body = {'subject': subject, 'records': records, 'to': to, 'prefix': prefix, 'aggregate': aggregate}
    try:
        result = _ask(base.rstrip('/') + FLOW_PATH, body, timeout).get('result')
    except (OSError, ValueError, urllib.error.URLError):
        return 'deny'
    r = result.get('result') if isinstance(result, dict) else None
    return r if r in ('allow', 'review') else 'deny'
