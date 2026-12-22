"""Turn the exposure services' findings into service desk tickets. NE-3.7.1, NE-3.7.3, and
NE-3.7.4.

The job runs each hour on Platform Prod's cluster, as the CronJob in
infra/kubernetes/dependency-track/exposure-intake.yaml. It reads the attack surface
service's assets and the leak service's public incidents, and sorts each into a class
from attack-surface.yaml:
  unrecorded-asset      a name or address not in the public zone or the access point's list
  unregistered-service  an open port the PPS baseline does not register inbound
  certificate           a public name whose certificate does not chain to DoD PKI, or has expired
  leaked-credential     a KESTREL secret found on a public site
Each finding gets a stable key, so a finding seen again updates nothing. A new one opens
a ticket in the EXPO project, assigned to its class's owner, due on its VPMP tier's
deadline from the day it was first seen. Each run also labels every open ticket past its
due date as overdue and comments for the ISSM.

The services' exports are read into the plain shapes classify() takes, which test_exposure.py
uses. The live API paths are confirmed on a live system before the job is enabled.

Run in the cluster:  python3.12 exposure.py
Environment: JIRA_URL, and ASM_TOKEN_FILE, LEAKS_TOKEN_FILE, and JIRA_TOKEN_FILE naming
the mounted tokens.
"""
import datetime as dt
import hashlib, ipaddress, json, os, sys, urllib.parse, urllib.request
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DOD_ISSUERS = ('DoD Root CA', 'DOD ID SW CA', 'DOD SW CA', 'DoD Interoperability Root CA')


def load(name, base=HERE):
    return yaml.safe_load(open(os.path.join(base, name), encoding='utf-8'))


def key_of(cls, subject):
    return 'exp-' + hashlib.sha256(f'{cls}:{subject}'.encode()).hexdigest()[:12]


def classify(assets, incidents, surface, dns, ppsm, today):
    """Findings from the attack surface assets and the leak incidents.

    assets: [{name, address, ports: [{protocol, port}], certificate: {issuer, not_after}}]
    incidents: [{id, kind, where}]
    """
    names = {r['name'] for r in dns['public_zone']['records']}
    addresses = [ipaddress.ip_address(a) for a in dns['public_zone']['access_point_addresses']]
    inbound = {(e['protocol'], int(e['port'])) for e in ppsm['entries'] if e['boundary'] == 'iap' and e['direction'] == 'inbound'}
    out = []

    def add(cls, subject, detail, account=None):
        c = surface['classes'][cls]
        f = {'key': key_of(cls, subject), 'class': cls, 'subject': subject, 'detail': detail, 'owner': c['owner'], 'tier': c['tier']}
        if account:
            f['account'] = account.lower()
        out.append(f)

    for a in assets:
        name, addr = a.get('name'), a.get('address')
        if name and name not in names:
            add('unrecorded-asset', name, f'{name} resolves outside KESTREL\'s public zone')
        if addr and ipaddress.ip_address(addr) not in addresses:
            add('unrecorded-asset', addr, f'{addr} is attributed to KESTREL but is not an access point address')
        for p in a.get('ports') or []:
            if (p['protocol'], int(p['port'])) not in inbound:
                add('unregistered-service', f"{addr or name}:{p['protocol']}/{p['port']}", f"{p['protocol']}/{p['port']} is open, and the PPS baseline registers no such inbound service")
        cert = a.get('certificate')
        if cert and name:
            expired = dt.date.fromisoformat(cert['not_after'][:10]) < today
            if expired or not cert.get('issuer', '').startswith(DOD_ISSUERS):
                add('certificate', name, f"{name} presents a certificate from {cert.get('issuer')}, valid to {cert['not_after'][:10]}")
    for i in incidents:
        add('leaked-credential', f"leak:{i['id']}", f"A {i.get('kind', 'secret')} found at {i.get('where', 'a public site')}", i.get('account'))
    return out


def exposure_events(findings):
    """One credential_exposure record for each new leaked credential that names a KESTREL
    account. The job prints them, and the cluster's container output carries them to
    Splunk, where compromised account identification joins them to the account's risk
    signals. DE-1.8.4. A leaked secret that names no account stays an EXPO ticket only."""
    return [{'event': 'credential_exposure', 'key': f['key'], 'account': f['account'], 'where': f['detail'],
             'source': 'leak-monitoring'} for f in findings if f['class'] == 'leaked-credential' and f.get('account')]


def due(tiers, tier, first_seen):
    return first_seen + dt.timedelta(days=tiers['tiers'][tier]['days'])


def ticket(finding, tiers, surface, first_seen):
    """The service desk fields for one new finding."""
    c = surface['classes'][finding['class']]
    note = f" Revoke and rotate it within {c['revoke_within_hours']} hours under the KMP, then complete forensic triage under VPMP Section 1." if c.get('revoke_within_hours') else ''
    return {'fields': {
        'project': {'key': surface['tracking']['project']},
        'issuetype': {'name': 'Task'},
        'summary': f"Exposure: {finding['class']}: {finding['subject']}",
        'description': finding['detail'] + '.' + note,
        'labels': [finding['key'], f"exposure-{finding['class']}", f"vpmp-{finding['tier']}"],
        'components': [{'name': finding['owner']}],
        'duedate': due(tiers, finding['tier'], first_seen).isoformat(),
    }}


def overdue(issues, surface, today):
    """The open issues past their due date that are not yet labeled overdue."""
    label = surface['tracking']['overdue_label']
    return [i['key'] for i in issues
            if i['fields'].get('duedate') and dt.date.fromisoformat(i['fields']['duedate']) < today and label not in i['fields']['labels']]


def call(url, token, method='GET', body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={'Authorization': f'Bearer {token}', 'Accept': 'application/json', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = r.read()
    return json.loads(text) if text else None


def main():
    surface, dns, ppsm = load('attack-surface.yaml'), load('dns.yaml'), load('ppsm.yaml')
    tiers = load('tiers.yaml', os.environ.get('VPMP_DIR', os.path.join(HERE, '..', 'vpmp')))
    read = lambda v: open(os.environ[v], encoding='utf-8').read().strip()
    jira, jtok = os.environ['JIRA_URL'].rstrip('/'), read('JIRA_TOKEN_FILE')
    today = dt.date.today()
    asm, leaks = surface['services']['asm'], surface['services']['leaks']
    # Placeholder paths and field names, each confirmed against its service's API on a
    # live system before the job is enabled.
    assets = call(f"{asm['api']}/api/1.0/inventory?limit=1000", read('ASM_TOKEN_FILE')).get('assets', [])
    incidents = call(f"{leaks['api']}/v1/public-incidents/secrets?per_page=100", read('LEAKS_TOKEN_FILE')) or []
    findings = classify([{'name': a.get('bd.hostname'), 'address': a.get('bd.ip_address'),
                          'ports': [{'protocol': 'tcp', 'port': p} for p in a.get('ports.ports') or []],
                          'certificate': ({'issuer': a.get('ssl.issuer'), 'not_after': a.get('ssl.not_after')} if a.get('ssl.issuer') else None)}
                         for a in assets],
                        [{'id': i['id'], 'kind': i.get('detector', {}).get('display_name', 'secret'), 'where': i.get('url', 'public GitHub'),
                          'account': i.get('matched_email')} for i in incidents],
                        surface, dns, ppsm, today)
    project = surface['tracking']['project']
    jql = urllib.parse.quote(f'project = {project} AND statusCategory != Done')
    open_issues = call(f'{jira}/rest/api/2/search?jql={jql}&fields=labels,duedate&maxResults=1000', jtok)['issues']
    known = {l for i in open_issues for l in i['fields']['labels']}
    opened = 0
    for f in findings:
        if f['key'] not in known:
            call(f'{jira}/rest/api/2/issue', jtok, 'POST', ticket(f, tiers, surface, today))
            opened += 1
    for e in exposure_events([f for f in findings if f['key'] not in known]):
        print(json.dumps(e))
    late = overdue(open_issues, surface, today)
    for k in late:
        call(f'{jira}/rest/api/2/issue/{k}', jtok, 'PUT', {'update': {'labels': [{'add': surface['tracking']['overdue_label']}]}})
        call(f'{jira}/rest/api/2/issue/{k}/comment', jtok, 'POST', {'body': (
            f"Past its due date. Escalated to the {surface['tracking']['escalate_to']}. It needs an exception under VPMP Section 5 and a POA&M item.")})
    print(f'{len(findings)} findings, {opened} new tickets, {len(late)} escalated')


if __name__ == '__main__':
    sys.exit(main())
