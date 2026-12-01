"""Import an OpenSCAP STIG scan into STIG Manager as reviews of the DISA STIG.

The SCAP Security Guide names its rules its own way, but each STIG-profile rule cites
the DISA vulnerability ID (V-nnnnnn) it implements. This script groups the scan's
results by that ID, takes the DISA rule for it from the STIG revision STIG Manager
holds, and saves one review per DISA rule on the asset:

- fail if any guide rule for it failed, which a remediated rule did not
- pass if every applied guide rule passed or was fixed
- notapplicable if the scanner found none of them applicable
- nothing at all if the scanner could not decide, so the rule stays unreviewed for
  an ISSO's manual check

Usage, from the kestrel repo root:
    python tools/stig/stigman_import.py --arf results.xml --stig-zip U_RHEL_9_V2R10_STIG.zip \\
        --collection "KESTREL data center" --asset dc-dns-01

STIG Manager's address, its OIDC token endpoint, and the account come from the
STIGMAN_API, STIGMAN_TOKEN_URL, STIGMAN_USER, and STIGMAN_PASSWORD environment
variables. In production the pipeline uses a service account, never a person's.
"""
import argparse, collections, json, os, re, sys, urllib.error, urllib.parse, urllib.request, zipfile
import xml.etree.ElementTree as ET

XCCDF = '{http://checklists.nist.gov/xccdf/1.2}'
API = os.environ.get('STIGMAN_API', 'http://localhost:54000/api')
TOKEN_URL = os.environ.get('STIGMAN_TOKEN_URL', 'http://localhost:8080/realms/stigman/protocol/openid-connect/token')
SCOPES = 'openid stig-manager:stig stig-manager:collection stig-manager:user stig-manager:op'


def token():
    body = urllib.parse.urlencode({'grant_type': 'password', 'client_id': os.environ.get('STIGMAN_CLIENT', 'stig-manager'),
                                   'username': os.environ['STIGMAN_USER'], 'password': os.environ['STIGMAN_PASSWORD'],
                                   'scope': SCOPES}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=body)))['access_token']


def call(method, path, tok, body=None, raw=None, ctype=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header('Authorization', f'Bearer {tok}')
    if data is not None:
        req.add_header('Content-Type', ctype or 'application/json')
    try:
        with urllib.request.urlopen(req) as r:
            text = r.read()
            return json.loads(text) if text else None
    except urllib.error.HTTPError as e:
        sys.exit(f'{method} {path} failed with {e.code}: {e.read().decode(errors="replace")[:800]}')


def multipart(field, filename, content):
    b = '----kestrel-stig-import'
    head = (f'--{b}\r\nContent-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
            'Content-Type: application/xml\r\n\r\n').encode()
    return head + content + f'\r\n--{b}--\r\n'.encode(), f'multipart/form-data; boundary={b}'


def scan_results(arf):
    """Map each DISA vulnerability ID to the guide rules and results the scan recorded for it."""
    vuln_of, results, tool = {}, {}, {}
    for _, el in ET.iterparse(arf):
        if el.tag == XCCDF + 'Rule':
            for ref in el.findall(XCCDF + 'reference'):
                if (ref.get('href') or '').endswith('#vulnerability_id'):
                    vuln_of.setdefault(el.get('id'), set()).add(ref.text.strip())
            el.clear()
        elif el.tag == XCCDF + 'rule-result':
            results[el.get('idref')] = el.find(XCCDF + 'result').text
            el.clear()
        elif el.tag == XCCDF + 'TestResult':
            tool = {'version': el.get('version'), 'end': el.get('end-time')}
    by_vuln = collections.defaultdict(list)
    for rule, res in results.items():
        for v in vuln_of.get(rule, ()):
            by_vuln[v].append((rule.replace('xccdf_org.ssgproject.content_rule_', ''), res))
    return by_vuln, tool


def verdict(items):
    applied = [r for _, r in items if r not in ('notselected', 'notapplicable')]
    if any(r == 'fail' for r in applied):
        return 'fail'
    if applied and all(r in ('pass', 'fixed') for r in applied):
        return 'pass'
    if not applied and any(r == 'notapplicable' for _, r in items):
        return 'notapplicable'
    return None  # undecided: notchecked, error, or not in the profile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arf', required=True)
    ap.add_argument('--stig-zip', help='The DISA STIG, imported if STIG Manager does not hold it yet')
    ap.add_argument('--benchmark', default='RHEL_9_STIG')
    ap.add_argument('--collection', required=True)
    ap.add_argument('--asset', required=True)
    ap.add_argument('--fqdn')
    a = ap.parse_args()
    tok = token()

    if not any(s['benchmarkId'] == a.benchmark for s in call('GET', '/stigs', tok)):
        if not a.stig_zip:
            sys.exit(f'STIG Manager does not hold {a.benchmark}. Pass --stig-zip.')
        # STIG Manager takes the STIG's XCCDF file, which DISA ships inside its zip.
        with zipfile.ZipFile(a.stig_zip) as z:
            name = next(n for n in z.namelist() if n.endswith('-xccdf.xml'))
            body, ctype = multipart('importFile', os.path.basename(name), z.read(name))
        # Importing a STIG is an administrator action, which STIG Manager requires be elevated explicitly.
        call('POST', '/stigs?elevate=true', tok, raw=body, ctype=ctype)
        print(f'imported {os.path.basename(a.stig_zip)}')
    rules = call('GET', f'/stigs/{a.benchmark}/revisions/latest/rules', tok)
    rule_of = {r['groupId']: r['ruleId'] for r in rules}

    me = call('GET', '/user', tok)
    col = next((c for c in call('GET', '/collections', tok) if c['name'] == a.collection), None)
    if col is None:
        col = call('POST', '/collections', tok, {'name': a.collection, 'description': 'Notional. KESTREL is fictional.',
                                                 'grants': [{'userId': me['userId'], 'roleId': 4}]})
    cid = col['collectionId']
    asset = next((x for x in call('GET', f'/assets?collectionId={cid}', tok) if x['name'] == a.asset), None)
    if asset is None:
        asset = call('POST', '/assets', tok, {'name': a.asset, 'collectionId': cid, 'description': 'Test host for the RHEL 9 STIG role',
                                              'ip': None, 'fqdn': a.fqdn, 'noncomputing': False, 'metadata': {},
                                              'stigs': [a.benchmark]})

    by_vuln, tool = scan_results(a.arf)
    reviews, counts, unmapped = [], collections.Counter(), 0
    for vuln, items in sorted(by_vuln.items()):
        res = verdict(items)
        if res is None:
            counts['left for manual review'] += 1
            continue
        if vuln not in rule_of:
            unmapped += 1
            continue
        detail = (f"OpenSCAP with the SCAP Security Guide {tool.get('version', '')} STIG profile, {tool.get('end', '')}. "
                  + '; '.join(f'{r}: {x}' for r, x in items if x != 'notselected'))
        reviews.append({'ruleId': rule_of[vuln], 'result': res, 'detail': detail[:32000], 'comment': '', 'autoResult': True})
        counts[res] += 1
    if reviews:
        call('POST', f"/collections/{cid}/reviews/{asset['assetId']}", tok, reviews)
    print(f"{a.asset} in {a.collection}: {dict(counts)}, {unmapped} not in the loaded STIG revision")


if __name__ == '__main__':
    main()
