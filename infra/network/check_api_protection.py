"""Check how API Management protects each API. NE-2.6.7 and NE-2.6.8.

The rules, from the SADD's NE-2.6 design and CMP Section 10:
  (1) Every API fronts an edge application whose backend is API Management, and every
      such application has an API.
  (2) Each API's schema is OpenAPI 3, and each operation has an ID and a method its
      application's WAF policy accepts. Every parameter is typed and bounded: a string by
      a pattern, an enumeration, or a maximum length, and a number by a minimum and a
      maximum. Every object refuses properties it does not declare, and bodies are JSON.
      Every operation carries the owner parameter in its path.
  (3) Each API enforces its routes. Its per-client limit is below its application's limit
      at the edge, and its body limit is within the WAF's.
  (4) Each registered partner names its nation by its three-letter code and its
      certificate by a SHA-1 fingerprint, once each, under a trust anchor the external
      trust register lists.
  (5) The gateway policy refuses a call without a verified certificate or from an
      unregistered one. Each API's policy runs the gateway policy first, limits each
      client, validates parameters and bodies in prevent mode without extra properties,
      and refuses a call naming another nation. The edge sets both identity headers itself
      on every route.

Run from the repository root: python infra/network/check_api_protection.py [api-protection.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
EDGE = os.path.join(INFRA, 'landing-zone', 'edge')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'api-protection.yaml'), encoding='utf-8'))
waf = yaml.safe_load(open(os.path.join(HERE, 'waf.yaml'), encoding='utf-8'))
trust = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'external-trust.yaml'), encoding='utf-8'))
tfvars = open(os.path.join(EDGE, 'kestrel.auto.tfvars'), encoding='utf-8').read()
main_tf = open(os.path.join(EDGE, 'main.tf'), encoding='utf-8').read()
gpol = open(os.path.join(EDGE, 'policies', 'global.xml.tftpl'), encoding='utf-8').read()
apol = open(os.path.join(EDGE, 'policies', 'api.xml.tftpl'), encoding='utf-8').read()
METHODS = {'get', 'put', 'post', 'delete', 'patch', 'head', 'options'}
errors = []

# The edge's applications, with their backends and limits.
edge = {m.group(1): {'backend': m.group(2), 'rpm': int(m.group(3))} for m in re.finditer(
    r'^\s*([a-z0-9-]+)\s*=\s*\{\s*host\s*=\s*"[^"]+",\s*backend\s*=\s*"([^"]+)",[^}]*requests_per_minute\s*=\s*(\d+)', tfvars, re.M)}
apim_apps = {a for a, e in edge.items() if e['backend'].startswith('apim.')}

# (1) Coverage.
apis = reg.get('apis') or {}
for a in sorted(apim_apps - {x['application'] for x in apis.values()}):
    errors.append(f'{a}: its edge backend is API Management, but no API fronts it')
for name, x in apis.items():
    if x['application'] not in apim_apps:
        errors.append(f"{name}: {x['application']} is not an edge application whose backend is API Management")


def deref(doc, node):
    seen = 0
    while isinstance(node, dict) and '$ref' in node and seen < 10:
        target = doc
        for part in node['$ref'].lstrip('#/').split('/'):
            target = target[part]
        node, seen = target, seen + 1
    return node


def bounded(schema):
    t = schema.get('type')
    if t == 'string':
        return any(k in schema for k in ('pattern', 'enum', 'maxLength'))
    if t in ('integer', 'number'):
        return 'minimum' in schema and 'maximum' in schema
    return t == 'boolean'


def objects(doc, node, path, out):
    """Every object schema under node, so each can be checked for extra properties."""
    node = deref(doc, node)
    if not isinstance(node, dict):
        return
    if node.get('type') == 'object':
        out.append((path, node))
        for k, v in (node.get('properties') or {}).items():
            objects(doc, v, f'{path}.{k}', out)
    if node.get('type') == 'array':
        objects(doc, node.get('items', {}), f'{path}[]', out)


# (2) and (3) Each API.
for name, x in apis.items():
    app = x['application']
    path = os.path.join(HERE, x['schema'])
    if not os.path.exists(path):
        errors.append(f'{name}: schema {x["schema"]} does not exist')
        continue
    doc = yaml.safe_load(open(path, encoding='utf-8'))
    if not str(doc.get('openapi', '')).startswith('3.'):
        errors.append(f'{name}: the schema must be OpenAPI 3')
    allowed = {m.lower() for m in (waf['applications'].get(app) or {}).get('methods', [])}
    owner = x.get('owner_parameter')
    found = []
    for route, item in (doc.get('paths') or {}).items():
        for method, op in item.items():
            if method not in METHODS:
                continue
            where = f'{name} {method.upper()} {route}'
            if not op.get('operationId'):
                errors.append(f'{where}: no operation ID')
            if method not in allowed:
                errors.append(f"{where}: {app}'s WAF policy does not accept {method.upper()}")
            if not owner or '{' + owner + '}' not in route:
                errors.append(f'{where}: the path must carry the owner parameter {owner}')
            for p in (item.get('parameters') or []) + (op.get('parameters') or []):
                p = deref(doc, p)
                if not bounded(deref(doc, p.get('schema') or {})):
                    errors.append(f"{where}: parameter {p.get('name')} must be typed and bounded")
            body = op.get('requestBody')
            if body:
                content = deref(doc, body).get('content') or {}
                if set(content) != {'application/json'}:
                    errors.append(f'{where}: a body must be JSON only')
                for c in content.values():
                    objects(doc, c.get('schema', {}), 'body', found)
            for code, resp in (op.get('responses') or {}).items():
                for c in (deref(doc, resp).get('content') or {}).values():
                    objects(doc, c.get('schema', {}), f'response {code}', found)
    for where, obj in found:
        if obj.get('additionalProperties') is not False:
            errors.append(f'{name}: {where} must refuse properties it does not declare')
        for k, v in (obj.get('properties') or {}).items():
            v = deref(doc, v)
            if v.get('type') in ('string', 'integer', 'number') and not bounded(v):
                errors.append(f'{name}: {where}.{k} must be bounded')
    if x.get('mode') != 'enforce':
        errors.append(f'{name}: an API enforces its routes')
    cpm = x.get('calls_per_minute', 0)
    if app in edge and not 0 < cpm < edge[app]['rpm']:
        errors.append(f"{name}: its per-client limit must be set and below the edge's {edge[app]['rpm']} a minute")
    if not 0 < x.get('max_body_bytes', 0) <= waf['policy_settings']['max_request_body_size_in_kb'] * 1024:
        errors.append(f'{name}: its body limit must be set and within the WAF body limit')

# (4) Partners.
anchors = {k for k, a in (trust.get('anchors') or {}).items() if a.get('scope') in ('partner_users', 'all')} | set((trust.get('partners') or {}).get('anchors') or [])
seen = set()
for p in reg.get('partners') or []:
    if not re.fullmatch(r'[A-Z]{3}', str(p.get('nation', ''))):
        errors.append(f"partner {p.get('nation')}: the nation must be its three-letter code")
    if not re.fullmatch(r'[0-9A-F]{40}', str(p.get('fingerprint', ''))):
        errors.append(f"partner {p.get('nation')}: the fingerprint must be a SHA-1 in upper-case hex")
    for k in ('nation', 'fingerprint'):
        if (k, p.get(k)) in seen:
            errors.append(f"partner {p.get('nation')}: {k} registered twice")
        seen.add((k, p.get(k)))
    if p.get('anchor') not in anchors:
        errors.append(f"partner {p.get('nation')}: its anchor is not in the external trust register")

# (5) The policies and the edge's headers.
g = reg['gateway']
if f'check-header name="${{verification_header}}"' not in gpol or '<value>SUCCESS</value>' not in gpol:
    errors.append('the gateway policy must refuse a call without a verified certificate')
if 'set-status code="403"' not in gpol or '${partner_map}' not in gpol:
    errors.append('the gateway policy must refuse a certificate that is not registered')
inbound = apol.split('<inbound>')[1].split('</inbound>')[0].strip()
if not inbound.startswith('<base />'):
    errors.append("each API's policy must run the gateway policy first")
for need, why in (('<rate-limit-by-key calls="${calls_per_minute}"', 'limit each client'),
                  ('specified-parameter-action="prevent" unspecified-parameter-action="prevent"', 'refuse undeclared or invalid parameters'),
                  ('action="prevent" allow-additional-properties="false"', 'refuse bodies outside the schema'),
                  ('unspecified-content-type-action="prevent"', 'refuse undeclared content types'),
                  ('MatchedParameters.GetValueOrDefault(&quot;nation&quot;', "refuse another nation's objects")):
    if need not in inbound:
        errors.append(f"each API's policy must {why}")
if 'rewrite_rule_set_name      = "client-identity"' not in main_tf or '{var_client_certificate_fingerprint}' not in main_tf \
        or '{var_client_certificate_verification}' not in main_tf:
    errors.append('the edge must set both identity headers itself on every route')

if errors:
    sys.exit('\n'.join(errors))
print(f"{len(apis)} APIs enforcing their schemas behind {g['name']}, {len(reg.get('partners') or [])} partner systems registered")
