"""Check KESTREL's custom indicator register. DI-5.4.4 and DI-5.4.5.

The rules:
  (1) Every indicator and attribute rule has a unique ID of its kind.
  (2) A file indicator is a SHA-256 or SHA-1 hash or a certificate thumbprint of the right
      length, and audits, blocks, or blocks and remediates. No allow indicator exists,
      since it would exempt a file from every protection.
  (3) A network indicator is one public address, a domain, or an http or https URL, with
      no range, wildcard, or internal address, and audits, warns, or blocks.
  (4) Every indicator and rule names a known source and approver, and expires after the
      demo clock and no more than max_days past it. Indicators carry a known severity.
  (5) The register stays under the tenant's limit.
  (6) Every attribute rule has a Splunk detection that names it, and YARA rules go to the
      ClamAV signatures in Artifactory.
  (7) The renderer raises an alert on every indicator, and CMP Section 7 points here.

Run from the repository root: python infra/endpoint/check_indicators.py [register]
"""
import datetime, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import indicators  # noqa: E402

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'indicators.yaml'), encoding='utf-8'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
detections = open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'endpoint-indicators.yaml'), encoding='utf-8').read()
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
errors = []
HEX = {'FileSha256': 64, 'FileSha1': 40, 'CertificateThumbprint': 40}
SEVERITIES = {'Informational', 'Low', 'Medium', 'High'}
# KESTREL's own and other non-public ranges, which an indicator may never name.
INTERNAL = [ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', '127.0.0.0/8', '169.254.0.0/16', '100.64.0.0/10', 'fc00::/7', 'fe80::/10', '::1/128')]
max_days = int(reg.get('max_days') or 0)


def common(i, kind):
    iid = i.get('id', '?')
    if i.get('source') not in (reg.get('sources') or []):
        errors.append(f'{iid}: names a source the register does not know')
    if i.get('approved_by') not in (reg.get('approvers') or []):
        errors.append(f'{iid}: must be approved by the Security Team')
    exp = i.get('expires')
    if not isinstance(exp, datetime.date):
        errors.append(f'{iid}: needs an expiry date')
    elif exp <= clock:
        errors.append(f'{iid}: expired on {exp}')
    elif (exp - clock).days > max_days:
        errors.append(f'{iid}: expires more than {max_days} days out, so it would escape re-review')
    if kind != 'attribute' and i.get('severity') not in SEVERITIES:
        errors.append(f'{iid}: needs a severity Defender for Endpoint knows')


# (1) IDs.
seen = set()
for kind, prefix in (('file', 'F'), ('network', 'N'), ('attribute_rules', 'A')):
    for i in reg.get(kind) or []:
        iid = i.get('id', '')
        if not re.fullmatch(rf'IOC-{prefix}-\d{{4}}', iid):
            errors.append(f'{iid or "?"}: a {kind} ID is IOC-{prefix}- and four digits')
        if iid in seen:
            errors.append(f'{iid}: used twice')
        seen.add(iid)

# (2) File indicators.
for i in reg.get('file') or []:
    n = HEX.get(i.get('type'))
    if not n:
        errors.append(f"{i.get('id')}: a file indicator is a SHA-256 or SHA-1 hash or a certificate thumbprint")
    elif not re.fullmatch(rf'[0-9a-f]{{{n}}}', str(i.get('value', ''))):
        errors.append(f"{i.get('id')}: is not a lower-case {i['type']} of {n} hex digits")
    if i.get('action') not in ('Audit', 'Block', 'BlockAndRemediate'):
        errors.append(f"{i.get('id')}: a file indicator audits, blocks, or blocks and remediates, never allows")
    common(i, 'file')

# (3) Network indicators.
for i in reg.get('network') or []:
    t, v = i.get('type'), str(i.get('value', ''))
    if t == 'IpAddress':
        try:
            a = ipaddress.ip_address(v)
            if any(a in net for net in INTERNAL):
                errors.append(f"{i.get('id')}: names an internal address, which Defender for Endpoint does not take")
        except ValueError:
            errors.append(f"{i.get('id')}: is not one address, and Defender for Endpoint takes no ranges")
    elif t == 'DomainName':
        if '*' in v or not re.fullmatch(r'(?=.{1,253}$)([a-z0-9-]{1,63}\.)+[a-z]{2,63}', v):
            errors.append(f"{i.get('id')}: is not a domain name without wildcards")
    elif t == 'Url':
        if not re.fullmatch(r'https?://[^\s*]+', v):
            errors.append(f"{i.get('id')}: is not an http or https URL without wildcards")
    else:
        errors.append(f"{i.get('id')}: a network indicator is an IpAddress, DomainName, or Url")
    if i.get('action') not in ('Audit', 'Warn', 'Block'):
        errors.append(f"{i.get('id')}: a network indicator audits, warns, or blocks, never allows")
    common(i, 'network')

# (4) and (6) Attribute rules.
for r in reg.get('attribute_rules') or []:
    common(r, 'attribute')
    if r.get('id') not in detections:
        errors.append(f"{r.get('id')}: no Splunk detection names this attribute rule")
y = reg.get('yara_rules') or {}
if 'ClamAV' not in str(y.get('delivered_to')) or 'artifactory' not in str(y.get('path')):
    errors.append('YARA rules go to the ClamAV signatures in Artifactory, since Defender for Endpoint takes none')

# (5) The tenant limit.
count = len(reg.get('file') or []) + len(reg.get('network') or [])
if count > int(reg.get('tenant_limit') or 0) or int(reg.get('tenant_limit') or 0) > 15000:
    errors.append(f'{count} indicators against a tenant limit of {reg.get("tenant_limit")}, which Microsoft sets at 15,000')

# (7) The renderer and the CMP.
rendered = indicators.body(reg)['Indicators']
if len(rendered) != count or not all(x['generateAlert'] for x in rendered):
    errors.append('the renderer must send every indicator, each raising an alert')
if not str(reg.get('api', '')).startswith('https://api-gov.securitycenter.microsoft.us/'):
    errors.append('the indicators load through the GCC High and DoD API host')
if 'infra/endpoint/indicators.yaml' not in cmp_text:
    errors.append('CMP Section 7 must point to infra/endpoint/indicators.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg.get('file') or [])} file and {len(reg.get('network') or [])} network indicators and "
      f"{len(reg.get('attribute_rules') or [])} attribute rule, each approved, sourced, and live until re-review")
