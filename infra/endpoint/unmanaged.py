"""Reconcile the devices Defender for Endpoint discovers against the inventory. DI-5.4.9.

Device discovery on the onboarded hosts finds devices on their networks that carry no
sensor. Each day find-unmanaged-devices.yml exports them with queries/unmanaged-devices.kql
and runs this, which sorts every device that is not onboarded into one of three results:
  coverage-gap   an inventory host in a coverage class that should carry a sensor. The
                 sensor is missing or broken, so the Platform Team re-runs onboarding.
  unrecorded     no inventory record matches its name or address. It is a rogue device
                 until the Platform Team records or removes it, and network access
                 control quarantines it in the meantime.
  recorded       an inventory record matches it, and no class expects a sensor on it, such
                 as a firewall, an HSM, or a management controller. No finding.
It writes one JSON line per device that is not recorded, plus one run line, for Splunk.

Run: python infra/endpoint/unmanaged.py OUT --discovered F --inventory F [--now ISO]
"""
import argparse, datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ISO = '%Y-%m-%dT%H:%M:%SZ'


def short(name):
    return (name or '').strip().lower().split('.')[0]


def expected_sensor_hosts(coverage_path, inventory_path):
    """Short names of every inventory host in a class whose sensor is onboarded."""
    cov = yaml.safe_load(open(coverage_path, encoding='utf-8'))
    inv = yaml.safe_load(open(inventory_path, encoding='utf-8'))
    groups = {}

    def walk(name, body):
        body = body or {}
        hosts = set((body.get('hosts') or {}).keys())
        for child, cbody in (body.get('children') or {}).items():
            hosts |= walk(child, cbody)
        groups[name] = groups.get(name, set()) | hosts
        return hosts

    for g, body in inv.items():
        walk(g, body)
    out = set()
    for c in cov.get('classes') or []:
        s = c.get('sensor') or {}
        if 'onboarding' in s.get('method', '') and not s.get('status'):
            for g in c.get('groups') or []:
                out |= {short(h) for h in groups.get(g, set())}
    return out


def rows(data):
    """Rows from the Advanced Hunting API's response, or a list already in row form."""
    return data.get('Results', []) if isinstance(data, dict) else data


def reconcile(discovered, inventory, expected, now):
    names = {short(r.get('name')) for r in inventory if r.get('name')}
    ips = {r.get('ip') for r in inventory if r.get('ip')}
    out = []
    for d in rows(discovered):
        if d.get('OnboardingStatus') == 'Onboarded':
            continue
        name, ip = short(d.get('DeviceName')), d.get('IPAddress') or ''
        if name and name in expected:
            result, why = 'coverage-gap', 'An inventory host whose class carries a sensor, which is not onboarded'
        elif (name and name in names) or (ip and ip in ips):
            result, why = 'recorded', 'An inventory record matches it, and no class expects a sensor on it'
        else:
            result, why = 'unrecorded', 'No inventory record matches its name or address'
        out.append({'time': now, 'kind': 'device', 'result': result, 'reason': why, 'device': d.get('DeviceName') or '',
                    'ip': ip, 'device_type': d.get('DeviceType') or '', 'onboarding_status': d.get('OnboardingStatus') or '',
                    'seen_by': d.get('SeenBy') or ''})
    return out


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument('out')
    a.add_argument('--discovered', required=True)
    a.add_argument('--inventory', required=True)
    a.add_argument('--coverage', default=os.path.join(HERE, 'coverage.yaml'))
    a.add_argument('--hosts', default=os.path.join(ROOT, 'infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'))
    a.add_argument('--now')
    o = a.parse_args(argv)
    now = o.now or dt.datetime.now(dt.timezone.utc).strftime(ISO)
    found = reconcile(json.load(open(o.discovered, encoding='utf-8')), json.load(open(o.inventory, encoding='utf-8')),
                      expected_sensor_hosts(o.coverage, o.hosts), now)
    findings = [r for r in found if r['result'] != 'recorded']
    with open(o.out, 'a', encoding='utf-8') as f:
        for r in findings:
            f.write(json.dumps(r) + '\n')
        f.write(json.dumps({'time': now, 'kind': 'run', 'devices': len(found), 'findings': len(findings)}) + '\n')
    print(f'{len(found)} devices without a sensor, {len(findings)} needing reconciliation')
    return 0


if __name__ == '__main__':
    sys.exit(main())
