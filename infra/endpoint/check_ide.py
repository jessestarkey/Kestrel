"""Check the IDE security plugins and the settings that distribute them. AP-2.1.1 and AP-2.1.3.

The rules, from ASP Section 3:
  (1) Every approved language in the coding standard is analyzed in standalone mode by a
      selected plugin, or is listed as pipeline-only with the scan that covers it, and
      SAST covers it either way.
  (2) Every plugin runs in standalone mode and sends no code anywhere, and at least one
      detects secrets.
  (3) The settings turn off VS Code's and the plugin's telemetry and the plugin's labs,
      bind no connected-mode server, and stop extension auto-update. They allow exactly
      the plugins and the language extensions, by full extension ID.
  (4) Each supported environment names a settings file that exists and a version with
      the AllowedExtensions policy.
  (5) Triage records a disposition and a reason for every dismissal, and a rule many
      developers dismiss goes to the SAST baseline review.
  (6) ASP Section 3 names the register, the settings, and the dismissal record.
  (7) AP-2.1.2. An assistant extension sends code only to the coding agent service, over a
      flow the network rulebase allows from the developer VDI pool to Platform Prod, and
      names the service module, which calls the model only through the AI gateway.

Run from the repository root: python infra/endpoint/check_ide.py [plugins.yaml] [vscode-settings.json] [asp]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'ide', 'plugins.yaml'), encoding='utf-8'))
settings = json.load(open(args[1] or os.path.join(HERE, 'ide', 'vscode-settings.json'), encoding='utf-8'))
asp = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
standard = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'coding-standard', 'standard.yaml'), encoding='utf-8'))
sast = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'sast', 'baseline.yaml'), encoding='utf-8'))
errors = []

# (1) Coverage.
plugins = reg.get('plugins', [])
analyzed = {lang for p in plugins for lang in (p.get('languages') or {})}
for lang in (e['language'] for e in standard['languages']):
    if lang not in analyzed and not str((reg.get('pipeline_only') or {}).get(lang, '')).strip():
        errors.append(f'{lang}: no plugin analyzes it, and it is not listed as pipeline-only with its scan')
    if lang not in sast['coverage']:
        errors.append(f'{lang}: SAST does not cover it, so nothing authoritative does')
    if lang not in (reg.get('language_support') or {}):
        errors.append(f'{lang}: names no language extension')
for lang in reg.get('pipeline_only') or {}:
    if lang in analyzed:
        errors.append(f'{lang}: is analyzed by a plugin, so it is not pipeline-only')

# (2) What the plugins do with code.
for p in plugins:
    if p.get('mode') != 'standalone' or p.get('sends_code') is not False:
        errors.append(f"{p.get('name')}: must run standalone and send no code outside the boundary")
    if not re.fullmatch(r'[A-Za-z0-9-]+\.[A-Za-z0-9-]+', str(p.get('extension'))):
        errors.append(f"{p.get('name')}: needs its full extension ID")
if not any(p.get('secrets') for p in plugins):
    errors.append('plugins: none detects secrets as code is written')

# (3) Settings.
WANT = {'telemetry.telemetryLevel': 'off', 'sonarlint.disableTelemetry': True, 'sonarlint.ideLabsEnabled': False,
        'extensions.autoUpdate': False, 'sonarlint.automaticAnalysis': True,
        'sonarlint.connectedMode.connections.sonarqube': [], 'sonarlint.connectedMode.connections.sonarcloud': []}
for key, want in WANT.items():
    if settings.get(key) != want:
        errors.append(f'settings: {key} must be {json.dumps(want)}, not {json.dumps(settings.get(key))}')
if settings.get('sonarlint.connectedMode.project') or settings.get('sonarlint.connectedMode.servers'):
    errors.append('settings: bind no connected-mode project or server')
allowed = settings.get('extensions.allowed') or {}
assistants = reg.get('assistants') or []
expect = {p['extension'] for p in plugins} | set((reg.get('language_support') or {}).values()) | {a['extension'] for a in assistants}
if set(allowed) != expect or not all(v is True for v in allowed.values()):
    errors.append(f'settings: extensions.allowed must allow exactly {sorted(expect)}, not {sorted(allowed)}')
if any('.' not in k or '*' in k for k in allowed):
    errors.append('settings: extensions.allowed names a whole publisher or a wildcard')

# (4) Environments.
for env in reg.get('environments', []):
    if not os.path.exists(os.path.join(HERE, 'ide', env.get('settings', ''))):
        errors.append(f"{env.get('name')}: its settings file {env.get('settings')} does not exist")
    if tuple(int(x) for x in str(env.get('minimum_version', '0')).split('.')) < (1, 96):
        errors.append(f"{env.get('name')}: needs version 1.96 or later, for the AllowedExtensions policy")
    if not env.get('distributed_by'):
        errors.append(f"{env.get('name')}: names no managed configuration that distributes it")

# (5) Triage.
tri = reg.get('triage') or {}
if not {'fixed', 'false-positive', 'not-applicable'} <= set(tri.get('dispositions', [])) or not tri.get('record'):
    errors.append('triage: needs the fixed, false-positive, and not-applicable dispositions and a record')
if not isinstance(tri.get('tuning_threshold_developers'), int) or tri['tuning_threshold_developers'] < 2:
    errors.append('triage: a rule goes to SAST tuning when at least two developers dismiss it')
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import ide_dismissals as D  # noqa: E402
if set(D.DISMISSALS) != set(tri.get('dispositions', [])) - {'fixed'} or D.THRESHOLD != tri.get('tuning_threshold_developers'):
    errors.append('triage: ide_dismissals.py carries different dispositions or a different threshold from the register')

# (6) The ASP.
for what, needle in {'the plugin register': 'infra/endpoint/ide/plugins.yaml', 'the settings': 'infra/endpoint/ide/vscode-settings.json',
                     'the dismissal record': str(tri.get('record'))}.items():
    if needle not in asp:
        errors.append(f'ASP: does not name {what}')

# (7) Assistants.
rulebase = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml'), encoding='utf-8'))
for a in assistants:
    ok_flow = any(a.get('flow') in (r.get('flows') or []) and r.get('action') == 'allow' and a.get('works_from') in (r.get('source') or [])
                  and 'plat-prod' in (r.get('to') or []) for r in rulebase.get('rules') or [])
    if a.get('sends_code_to') != 'coding-agent' or not ok_flow:
        errors.append(f"{a.get('name')}: sends code only to the coding agent service, over an allowed flow from its VDI pool")
    svc = os.path.join(ROOT, str(a.get('service')))
    if not os.path.exists(svc) or 'import completion' not in open(svc, encoding='utf-8').read():
        errors.append(f"{a.get('name')}: names a service module that calls the model through the AI gateway")
    if not re.fullmatch(r'[A-Za-z0-9-]+\.[A-Za-z0-9-]+', str(a.get('extension'))):
        errors.append(f"{a.get('name')}: needs its full extension ID")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(plugins)} IDE plugins in standalone mode with telemetry off, covering {len(analyzed)} of "
      f"{len(standard['languages'])} approved languages, the rest by the pipeline, with every dismissal recorded")
