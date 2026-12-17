"""Check KESTREL's web application firewall policies. NE-2.6.1 to NE-2.6.4 and NE-2.6.6.

The rules:
  (1) Every application in the edge root has a policy entry, and every entry is an
      application the edge root fronts, so no listener is left without its policy.
  (2) The managed rule set is Microsoft's Default Rule Set at version 2.1 or later.
  (3) The request body is inspected, and its size and file uploads are enforced within
      Application Gateway's limits.
  (4) Each application names the methods it accepts, from the standard set, and never
      TRACE or CONNECT. Each blocked path is a prefix starting with a slash.
  (5) Each policy is in Prevention or Detection mode. A policy in Detection records the
      day it started, and once its window passes on the demo clock, it fails unless the
      board extended it.
  (6) Every policy runs Microsoft's Bot Manager rule set 1.1 or later. Each application
      names its sign-in paths, each a prefix starting with a slash, or says why it has
      none. The sign-in limit is at most the stated ceiling and below every
      application's own request limit.

Run from the repository root: python infra/network/check_waf.py [register] [edge-tfvars]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'waf.yaml'), encoding='utf-8'))
tfvars = open(args[1] or os.path.join(ROOT, 'infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
METHODS = {'GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'}
errors = []

# (1) The edge root's applications: each line in its apps map that names a host.
block = re.search(r'^apps = \{(.*?)^\}', tfvars, re.M | re.S)
edge = set(re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{\s*host\s*=', block.group(1), re.M)) if block else set()
if not edge:
    errors.append('the edge root lists no applications')
apps = reg.get('applications') or {}
for a in sorted(edge - set(apps)):
    errors.append(f'{a}: fronted by the edge but has no WAF policy entry')
for a in sorted(set(apps) - edge):
    errors.append(f'{a}: has a WAF policy entry but the edge does not front it')

# (2) The managed rule set.
mrs = reg['managed_rule_set']
version = tuple(int(x) for x in str(mrs.get('version', '0')).split('.'))
if mrs.get('type') != 'Microsoft_DefaultRuleSet' or version < (2, 1):
    errors.append("the managed rule set must be Microsoft's Default Rule Set 2.1 or later")

# (3) Request inspection.
ps = reg['policy_settings']
for k in ('request_body_check', 'request_body_enforcement', 'file_upload_enforcement'):
    if ps.get(k) is not True:
        errors.append(f'policy setting {k} must be on')
if not 8 <= ps.get('request_body_inspect_limit_in_kb', 0) <= 2048:
    errors.append('the body inspection limit must be 8 KB to 2 MB')
if not 8 <= ps.get('max_request_body_size_in_kb', 0) <= 2048:
    errors.append('the enforced body size must be 8 KB to 2 MB')
if ps.get('max_request_body_size_in_kb', 0) > ps.get('request_body_inspect_limit_in_kb', 0):
    errors.append('a body larger than the inspection limit would pass partly uninspected')
if not 1 <= ps.get('file_upload_limit_in_mb', 0) <= 4000:
    errors.append('the file upload limit must be 1 MB to 4 GB')

# (6) Bots and sign-in limits.
bots = reg.get('bot_rule_set') or {}
bv = tuple(int(x) for x in str(bots.get('version', '0')).split('.'))
if bots.get('type') != 'Microsoft_BotManagerRuleSet' or bv < (1, 1):
    errors.append("every policy must run Microsoft's Bot Manager rule set 1.1 or later")
sil = reg.get('sign_in_limit') or {}
limit = sil.get('requests_per_minute', 0)
if not 0 < limit <= sil.get('max_requests_per_minute', 0) <= 60:
    errors.append('the sign-in limit must be set, at most its ceiling, and the ceiling at most 60 a minute')
app_limits = dict(re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{[^}]*requests_per_minute\s*=\s*(\d+)', block.group(1), re.M)) if block else {}
for a, rpm in app_limits.items():
    if limit >= int(rpm):
        errors.append(f'{a}: its own limit of {rpm} a minute must stay above the sign-in limit')
for a, p in apps.items():
    paths = p.get('sign_in_paths')
    if paths is None:
        errors.append(f'{a}: name its sign-in paths')
    elif not paths and not p.get('no_sign_in'):
        errors.append(f'{a}: names no sign-in paths and does not say why')
    for path in paths or []:
        if not str(path).startswith('/'):
            errors.append(f'{a}: sign-in path {path} must start with a slash')

# (4) and (5) Each application.
days = reg['tuning']['max_detection_days']
if not 0 < days <= 30 or not reg['tuning'].get('approver'):
    errors.append('tuning allows at most 30 days in Detection, with a named approver')
for a, p in apps.items():
    m = p.get('methods') or []
    if not m or not set(m) <= METHODS:
        errors.append(f'{a}: methods must be a non-empty subset of {sorted(METHODS)}, never TRACE or CONNECT')
    for path in p.get('blocked_paths') or []:
        if not str(path).startswith('/'):
            errors.append(f'{a}: blocked path {path} must start with a slash')
    mode = p.get('mode')
    if mode == 'Prevention':
        continue
    if mode != 'Detection':
        errors.append(f'{a}: mode must be Prevention or Detection')
        continue
    try:
        since = dt.date.fromisoformat(str(p.get('detection_since')))
    except ValueError:
        errors.append(f'{a}: Detection mode must record the day it started')
        continue
    ext = p.get('extension') or {}
    extended = re.fullmatch(r'CCB-\d{4}-\d{3}', str(ext.get('decision', ''))) and str(ext.get('until', '')) >= str(clock)
    if (clock - since).days > days and not extended:
        errors.append(f'{a}: in Detection since {since}, past its {days} days, with no board extension')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
detecting = sorted(a for a, p in apps.items() if p['mode'] == 'Detection')
print(f"{len(apps)} applications with their own WAF policy under DRS {mrs['version']} and the bot rule set {bots['version']}, "
      + (f"{', '.join(detecting)} tuning in Detection" if detecting else 'every one in Prevention'))
