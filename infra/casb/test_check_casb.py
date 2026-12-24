"""Prove check_casb.py rejects discovery or posture management that drifts from what
KESTREL admits, and discovery_upload.py plans the API's calls. ID-1.6.2.

Each case copies the sources in memory, breaks one thing, and expects the check to name
the rule. The upload cases write export files under a temporary directory. Nothing is
written to the repository, and no case depends on the demo clock.
Run from the repository root: python infra/casb/test_check_casb.py
"""
import copy, os, shutil, sys, tempfile, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_casb as C  # noqa: E402
import discovery_upload as U  # noqa: E402

base = C.sources()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def case(name, change, rule):
    s = copy.deepcopy(base)
    change(s)
    expect(f'rejected: {name}', any(e.startswith(rule) for e in C.check(s)))


expect('the committed register passes', C.check(base) == [])
case('an admitted destination with no sanctioned application', lambda s: s['casb']['sanctioned'].pop(0), '(1)')
case('a sanctioned application the rule base does not admit', lambda s: s['casb']['sanctioned'].append({'app': 'File sharing', 'egress': 'file-share-endpoints'}), '(1)')
case('a new allow-list entry nobody sanctioned', lambda s: s['rulebase']['url_categories'].update({'kestrel-new-feed': {'flows': ['F30'], 'urls': ['feed.example']}}), '(1)')
case('a deny list sanctioned as an application', lambda s: s['casb']['sanctioned'].append({'app': 'Indicators', 'egress': 'kestrel-indicator-addresses'}), '(1)')
case('a firewall discovery does not read', lambda s: s['casb']['discovery']['data_sources'].pop(), '(2)')
case('a new egress firewall without a data source', lambda s: next(d for d in s['devices']['classes'] if d['id'] == 'palo-alto-firewalls')['devices'].append('second alternate site firewall'), '(2)')
case('a data source with no API source value', lambda s: s['casb']['discovery']['data_sources'][0].update(source='PANOS'), '(2)')
case('an export reading another index', lambda s: s['casb']['discovery']['export'].update(index='network'), '(2)')
case('an upload identity granting more than discovery', lambda s: next(a for a in s['workloads']['application_identities'] if a['name'] == 'KESTREL CASB Discovery Upload').update(grants='defender-xdr'), '(3)')
case('an upload holding a wider permission', lambda s: s['casb']['discovery']['upload'].update(permission='Discovery.manage, Alert.manage'), '(3)')
case('an upload leaving through no rule', lambda s: s['casb']['discovery']['upload'].update(rule='f99-anywhere'), '(3)')
case('an admitted SaaS tenant without posture management', lambda s: s['casb']['posture'].update(tenants=[]), '(4)')
case('a posture tenant with no triage window', lambda s: s['casb']['posture']['tenants'][0].pop('triage_days'), '(4)')
case('posture findings with only one disposition', lambda s: s['casb']['posture'].update(dispositions=['remediate']), '(4)')
case('an unsanctioned application with no detection', lambda s: s['casb']['unsanctioned'].update(detection='No such detection'), '(5)')
case('a detection off the alerts index', lambda s: s['detections']['detections'][0].update(search='index=pan dest_zone=outside'), '(5)')

d = tempfile.mkdtemp()
try:
    for ds in base['casb']['discovery']['data_sources'][:2]:
        open(os.path.join(d, f"{ds['name']}.log"), 'w', encoding='utf-8').write('traffic line\n')
    steps = U.plan(d)
    good = [x for x in steps if 'error' not in x]
    expect('one upload is planned for each export file', len(good) == 2)
    expect('a data source with no export file is reported', any('no export file' in x.get('error', '') for x in steps))
    q = urllib.parse.parse_qs(urllib.parse.urlparse(good[0]['initiate']).query)
    expect('the initiate call names the file and its source value', q['filename'] == [f"{good[0]['data_source']}.log"] and q['source'] == ['PALO_ALTO'])
    expect('the initiate call is the upload URL path', urllib.parse.urlparse(good[0]['initiate']).path == '/api/v1/discovery/upload_url/')
    expect('the finalize call names the continuous report data source and asks for no snapshot',
           good[0]['finalize'].endswith('/api/v1/discovery/done_upload/') and good[0]['finalize_body']['inputStreamName'] == good[0]['data_source']
           and 'uploadAsSnapshot' not in good[0]['finalize_body'])
    big = os.path.join(d, f"{base['casb']['discovery']['data_sources'][0]['name']}.log")
    with open(big, 'wb') as f:
        f.seek(U.MAX_BYTES)
        f.write(b'\0')
    expect('a file over the single-request limit is refused', any('over the single-request limit' in x.get('error', '') for x in U.plan(d)))
finally:
    shutil.rmtree(d, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print('check_casb.py passes the committed register and rejects 16 broken copies, and discovery_upload.py plans the API calls')
