"""Check SaaS discovery and posture management against what KESTREL admits. ID-1.6.2, under
AMP Section 12 and infra/casb/casb.yaml.

The rules:
  (1) Every outside destination the shared rule base admits is one sanctioned application,
      apart from the deny lists named as not applications, and every sanctioned
      application names a destination the rule base admits. So the allow-list and the
      sanctioned list are one list, and anything discovery finds outside it is a finding.
  (2) Discovery reads every firewall that carries traffic outside the boundary: one data
      source per device in the firewall baseline, each with a Cloud Discovery API source
      value, and the export reads the firewall index Splunk collects.
  (3) The upload runs as an application identity in the workload inventory that the
      Security Team owns and that grants only Defender for Cloud Apps, holding only the
      Discovery.manage permission, and it leaves through a rule the rule base holds.
  (4) Every SaaS service the tenant baseline admits is connected for posture management,
      with its owner, its recommendation source, a triage window, and the dispositions.
  (5) An unsanctioned application is tagged, raises the named Splunk detection, which
      reads the alerts index, and has a remedy.

Run from the repository root: python infra/casb/check_casb.py [casb.yaml]
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# The Cloud Discovery API's source values for the firewall families KESTREL runs.
SOURCES = {'PALO_ALTO', 'PALO_ALTO_LEEF', 'PALO_ALTO_LEEF_SYSLOG', 'PALO_ALTO_SYSLOG'}
PERMISSION = 'Discovery.manage'


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def sources(path=None):
    return dict(casb=yaml.safe_load(open(path or os.path.join(HERE, 'casb.yaml'), encoding='utf-8')),
                rulebase=y('infra', 'network', 'rulebase.yaml'),
                devices=y('infra', 'network', 'device-baselines.yaml'),
                tenant=y('infra', 'identity', 'tenant-baseline.yaml'),
                workloads=y('infra', 'identity', 'workloads.yaml'),
                splunk=y('infra', 'splunk', 'sources.yaml'),
                detections=y('infra', 'splunk', 'detections', 'saas-discovery.yaml'))


def check(s):
    errors = []
    c, rb = s['casb'], s['rulebase']
    # (1)
    admitted = set(rb.get('url_categories') or {}) | set(rb.get('dynamic_lists') or {})
    deny = set(c.get('not_applications') or [])
    named = [a.get('egress') for a in c.get('sanctioned') or []]
    for d in sorted(admitted - deny - set(named)):
        errors.append(f'(1) {d}: the rule base admits it, but no sanctioned application names it')
    for d in named:
        if d not in admitted or d in deny:
            errors.append(f'(1) {d}: a sanctioned application names it, but the rule base admits no such destination')
        if named.count(d) > 1:
            errors.append(f'(1) {d}: names more than one sanctioned application')
    # (2)
    disc = c.get('discovery') or {}
    fw = next((d for d in s['devices'].get('classes') or [] if d.get('id') == 'palo-alto-firewalls'), None)
    devices = set((fw or {}).get('devices') or [])
    ds = disc.get('data_sources') or []
    read = [d.get('firewall') for d in ds]
    if not devices or set(read) != devices or len(read) != len(set(read)):
        errors.append(f'(2) discovery reads {sorted(read)}, not one data source for each egress firewall {sorted(devices)}')
    for d in ds:
        if d.get('source') not in SOURCES or not d.get('name'):
            errors.append(f"(2) {d.get('name')}: names a Cloud Discovery API source value for its firewall")
    pan = next((x for x in s['splunk'].get('sources') or [] if x.get('id') == 'firewalls'), {})
    if (disc.get('export') or {}).get('index') != pan.get('index') or f"index={pan.get('index')}" not in (disc.get('export') or {}).get('search', ''):
        errors.append(f"(2) the export reads index {(disc.get('export') or {}).get('index')}, not the firewall index {pan.get('index')}")
    # (3)
    up = disc.get('upload') or {}
    ident = next((a for a in s['workloads'].get('application_identities') or [] if a.get('name') == up.get('identity')), None)
    if not ident or ident.get('owner') != 'Security Team' or ident.get('grants') != 'mdca':
        errors.append(f"(3) the upload identity {up.get('identity')} is an application identity the Security Team owns that grants only mdca")
    if up.get('permission') != PERMISSION:
        errors.append(f"(3) the upload holds {up.get('permission')}, not only {PERMISSION}")
    rule = next((r for r in rb.get('rules') or [] if r.get('name') == up.get('rule')), None)
    if not rule or up.get('flow') not in (rule.get('flows') or []) or rule.get('action') != 'allow':
        errors.append(f"(3) the upload leaves through {up.get('rule')}, which must be an allow rule carrying {up.get('flow')}")
    if not os.path.exists(os.path.join(ROOT, up.get('script') or 'missing')):
        errors.append(f"(3) the upload script {up.get('script')} does not exist")
    # (4)
    p = c.get('posture') or {}
    connected = {t.get('service'): t for t in p.get('tenants') or []}
    for svc in (s['tenant'].get('consent') or {}).get('admitted_saas') or []:
        t = connected.get(svc['service'])
        if not t:
            errors.append(f"(4) {svc['service']}: the tenant baseline admits it, but it is not connected for posture management")
            continue
        if not t.get('connector') or not t.get('recommendations') or not t.get('owner') or not isinstance(t.get('triage_days'), int):
            errors.append(f"(4) {svc['service']}: names its connector, recommendation source, owner, and triage window in days")
    if len(p.get('dispositions') or []) < 2:
        errors.append('(4) posture findings are remediated or taken to risk acceptance')
    # (5)
    u = c.get('unsanctioned') or {}
    det = next((d for d in s['detections'].get('detections') or [] if d.get('name') == u.get('detection')), None)
    if not u.get('tag') or not u.get('remedy') or not det or 'index=alerts' not in det.get('search', ''):
        errors.append(f"(5) an unsanctioned application is tagged, raises {u.get('detection')} on the alerts index, and has a remedy")
    return errors


if __name__ == '__main__':
    s = sources(sys.argv[1] if len(sys.argv) > 1 else None)
    errs = check(s)
    if errs:
        sys.exit('SaaS discovery check failed:\n  ' + '\n  '.join(errs))
    print(f"SaaS discovery: {len(s['casb']['sanctioned'])} sanctioned applications matching the rule base, "
          f"{len(s['casb']['discovery']['data_sources'])} firewalls uploaded, and {len(s['casb']['posture']['tenants'])} SaaS tenant under posture management")
