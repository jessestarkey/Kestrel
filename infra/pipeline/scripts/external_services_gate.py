"""Refuse a release that calls a provider-hosted service the external service inventory does not list for it. AP-2.9.1.

The release pipeline runs this before the release key signs anything. It reads the
application's deployment configuration, such as its rendered manifests and Helm values,
and finds every host name in a cloud provider's service domains. Each must be the private
endpoint of a service in infra/inventory/external-services.yaml that lists this
application as a consumer. A host that is not, or a service the application is not
registered to call, refuses the release, so an inventory entry exists before a new
dependency reaches a fielded release. Sign-in hosts are left to the Identity focus area.

Run in a job: python3 external_services_gate.py <application key or Assets key> <config dir>
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PROVIDER_DOMAINS = ('.usgovcloudapi.net', '.azure.us', '.microsoft.us', '.azure.net', '.windows.net', '.microsoft.com')
SIGN_IN = {'login.microsoftonline.us', 'login.microsoftonline.com', 'graph.microsoft.us', 'dod-graph.microsoft.us'}
HOST = re.compile(r'\b((?:[a-z0-9-]+\.)+[a-z]{2,})\b', re.I)
TEXT = ('.yaml', '.yml', '.json', '.env', '.toml', '.ini', '.conf', '.properties', '.tfvars')


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


def endpoints(register, private_endpoints):
    """{fqdn: (service id, set of consumers)} for every registered service with a private endpoint."""
    fqdn = {e['service']: e.get('fqdn') for e in private_endpoints['endpoints'] if e.get('fqdn')}
    out = {}
    for sid, s in register['services'].items():
        pe = (s.get('egress') or {}).get('private_endpoint')
        if pe and fqdn.get(pe):
            out[fqdn[pe].lower()] = (sid, set(s['consumers']))
    return out


def judge(app, hosts, known):
    errs = []
    for h in sorted(hosts):
        if h in SIGN_IN:
            continue
        if h not in known:
            errs.append(f'{h} is a provider-hosted service with no entry in the external service inventory')
        elif app not in known[h][1]:
            errs.append(f'{h} is {known[h][0]}, which the inventory does not list {app} as calling')
    return errs


def provider_hosts(folder):
    found = set()
    for d, _, files in os.walk(folder):
        for f in files:
            if f.endswith(TEXT):
                for h in HOST.findall(open(os.path.join(d, f), encoding='utf-8', errors='replace').read()):
                    if h.lower().endswith(PROVIDER_DOMAINS):
                        found.add(h.lower())
    return found


def main():
    key, folder = sys.argv[1], sys.argv[2]
    apps = load(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'))['applications']
    app = next((k for k, a in apps.items() if a.get('assets') == key), key)
    known = endpoints(load(os.path.join(ROOT, 'infra', 'inventory', 'external-services.yaml')),
                      load(os.path.join(ROOT, 'infra', 'network', 'private-endpoints.yaml')))
    errs = judge(app, provider_hosts(folder), known)
    for e in errs:
        print(f'REFUSED: {e}')
    print(f'{app}: every provider-hosted service it calls is in the inventory' if not errs else
          f'{app}: register each service in infra/inventory/external-services.yaml before release')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
