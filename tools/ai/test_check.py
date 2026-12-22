"""Prove check.py accepts the real inventory and rejects copies that break the charter.

Each case changes a copy of the register, the discovery record, the intake records, or
the OpenTofu code one way and expects the check to fail for that reason.
Run from the repository root: python tools/ai/test_check.py
"""
import copy, datetime, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
REG = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
DISC = yaml.safe_load(open(os.path.join(HERE, 'discovery.yaml'), encoding='utf-8'))
RECORDS = os.path.join(ROOT, 'infra', 'jira', 'records')


def ago(days):
    return (CLOCK - datetime.timedelta(days=days)).isoformat()


def uc(reg, uid):
    return next(u for u in reg['use_cases'] if u['id'] == uid)


def feature(disc, product):
    return next(f for f in disc['vendor_features'] if f['product'] == product)


APPS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))


def dev_test(apps):
    """The inventory with the embedding model's record moved to ML Dev/Test, as a platform model's would be."""
    apps['models']['embedding']['segment'] = 'ML Dev/Test'


def run(reg, disc, record=None, tf=None, apps=None):
    with tempfile.TemporaryDirectory() as tmp:
        paths = [os.path.join(tmp, 'use-cases.yaml'), os.path.join(tmp, 'discovery.yaml')]
        for p, data in zip(paths, (reg, disc)):
            yaml.safe_dump(data, open(p, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
        records, iac = os.path.join(tmp, 'records'), os.path.join(tmp, 'infra')
        shutil.copytree(RECORDS, records)
        os.makedirs(iac)
        if record:
            yaml.safe_dump(record, open(os.path.join(records, 'sample.yaml'), 'w', encoding='utf-8'), sort_keys=False)
        if tf:
            open(os.path.join(iac, 'main.tf'), 'w', encoding='utf-8').write(tf)
        env = dict(os.environ, AI_CHECK_RECORDS=records, AI_CHECK_IAC=iac)
        if apps:
            inv = copy.deepcopy(APPS)
            apps(inv)
            env['AI_CHECK_APPS'] = os.path.join(tmp, 'applications.yaml')
            yaml.safe_dump(inv, open(env['AI_CHECK_APPS'], 'w', encoding='utf-8'), sort_keys=False)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py')] + paths, capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr


AI_RECORD = {'record': 'Sample', 'status': 'Approved', 'answers': {'AI use and model sourcing': 'Vendor-hosted model', 'Agent capabilities': 'None', 'AI inputs and outputs': 'None'}}
OPENAI = 'resource "azurerm_cognitive_account" "openai" {\n  kind = "OpenAI"\n}\n'


def platform(**over):
    """A sound platform model, admitted ten days ago, whose likeliest use could affect a flight."""
    p = {'model': 'embedding', 'sponsor': 'ML Team lead', 'tier': 'High', 'admitted': ago(10), 'removal_review': ago(-150),
         'condition': 'Experimentation only, reached from ML Dev/Test, with no training or fine-tuning on mission data',
         'likely_uses': [{'affects_flight': True, 'acts': 'none', 'output': 'mission', 'reviewed': True, 'data': [], 'reach': ['internal']},
                         {'affects_flight': False, 'acts': 'none', 'output': 'support', 'reviewed': True, 'data': [], 'reach': ['internal']}]}
    p.update(over)
    return p


def case(name, expect, edit=None, record=None, tf=None, iac=None, apps=None):
    reg, disc = copy.deepcopy(REG), copy.deepcopy(DISC)
    if edit:
        edit(reg, disc)
    if iac:
        disc['iac'] = iac
    return name, expect, reg, disc, record, tf, apps


def retire(reg, _):
    u = uc(reg, 'AIUC-006')
    u.update(status='retired', retired=ago(1), reason='Replaced by a Splunk feature')


CASES = [
    case('the real inventory passes', None),
    case('an intake record with an AI answer that maps to a use case passes', None, record=dict(AI_RECORD, ai_use_case='AIUC-004')),
    case('a declared AI service mapped to a model passes', None, tf=OPENAI, iac={'infra/main.tf:azurerm_cognitive_account.openai': 'foundation'}),
    case('a recorded tier the criteria do not give fails', 'criteria give', lambda r, d: uc(r, 'AIUC-007').update(tier='High')),
    case('an agent acting without approval left at Moderate fails', 'criteria give High',
         lambda r, d: uc(r, 'AIUC-007')['criteria'].update(acts='autonomous')),
    case('mission output no person reviews left at Moderate fails', 'criteria give High',
         lambda r, d: uc(r, 'AIUC-002')['criteria'].update(reviewed=False)),
    case('a partner-callable use case left at Low fails', 'criteria give Moderate',
         lambda r, d: uc(r, 'AIUC-006')['criteria'].update(reach=['internal', 'partners'])),
    case('personal information left at Low fails', 'criteria give Moderate',
         lambda r, d: uc(r, 'AIUC-006')['criteria'].update(data=['personal'])),
    case('an unknown criteria answer fails', 'invalid or missing criteria', lambda r, d: uc(r, 'AIUC-001')['criteria'].update(acts='sometimes')),
    case('a missing sponsor fails', 'lacks sponsor', lambda r, d: uc(r, 'AIUC-003').pop('sponsor')),
    case('a duplicate id fails', 'more than once', lambda r, d: r['use_cases'].append(copy.deepcopy(uc(r, 'AIUC-001')))),
    case('a model missing from Section 8 fails', 'differ from the charter', lambda r, d: r['models'].update(speech='Speech-to-text model')),
    case('a use case naming an unlisted model fails', 'does not list', lambda r, d: uc(r, 'AIUC-004')['models'].append('reranker')),
    case('a Section 7 model no use case names fails', 'named by no current use case', lambda r, d: uc(r, 'AIUC-004')['models'].remove('embedding')),
    case('an overdue High reassessment fails', 'overdue', lambda r, d: uc(r, 'AIUC-001').update(assessed=ago(200))),
    case('an assessment after the clock fails', 'after the demo clock', lambda r, d: uc(r, 'AIUC-002').update(assessed=ago(-3))),
    case('an approval without the board decision fails', 'approved without', lambda r, d: uc(r, 'AIUC-002').pop('decision')),
    case('a retired use case still linking models fails', 'retired without', retire),
    case('a platform model past its removal review fails', 'past its removal review',
         lambda r, d: r['platform_models'].append({'model': 'embedding', 'sponsor': 'ML Team lead', 'tier': 'Moderate', 'removal_review': ago(5)})),
    case('a sound platform model passes', None, lambda r, d: r['platform_models'].append(platform()), apps=dev_test),
    case('a platform model deployed beyond ML Dev/Test fails', 'beyond ML Dev/Test', lambda r, d: r['platform_models'].append(platform())),
    case('a platform model tiered below its likely uses fails', 'but its likely uses reach High',
         lambda r, d: r['platform_models'].append(platform(tier='Moderate'))),
    case('a platform model with no likely uses fails', 'no likely uses', lambda r, d: r['platform_models'].append(platform(likely_uses=[]))),
    case('a platform model not held to experimentation fails', 'not held to experimentation',
         lambda r, d: r['platform_models'].append(platform(condition='Any use'))),
    case('a platform model whose removal review is too far off fails', 'more than 180 days',
         lambda r, d: r['platform_models'].append(platform(removal_review=ago(-400)))),
    case('a platform model intake record that submits another model fails', 'not filed or submits another model',
         lambda r, d: r['platform_models'].append(platform(intake='ai-cloud-detection'))),
    case('an intake record with an AI answer and no use case fails', 'maps to no use case', record=AI_RECORD),
    case('a vendor feature naming an unknown contract fails', 'does not hold', lambda r, d: feature(d, 'GitLab').update(contract='C99')),
    case('a vendor feature with an unknown state fails', 'valid state', lambda r, d: feature(d, 'GitLab').update(state='paused')),
    case('a switched-off feature whose host the firewall allows fails', 'allows its vendor host',
         lambda r, d: feature(d, 'GitLab')['hosts'].append('api.github.com')),
    case('a declared AI service mapped to no model fails', 'maps to no model', tf=OPENAI),
    case('a sweep older than a quarter fails', 'not within the quarter', lambda r, d: d['sweeps'][-1].update(date=ago(120))),
    case('a sweep finding left unresolved fails', 'neither inventoried nor switched off',
         lambda r, d: d['sweeps'][-1]['found'].append({'what': 'an Azure OpenAI account in Data Dev'})),
    case('a certified version record of the model passes', None, lambda r, d: uc(r, 'AIUC-001')['runs_on'].update({'onboard-detection': 'KMOD-001-v1'})),
    case('a use case naming a model with no linked version fails', 'links versions for', lambda r, d: uc(r, 'AIUC-004')['runs_on'].pop('embedding')),
    case('a vendor model at a version its registration does not pin fails', 'registration pins', lambda r, d: uc(r, 'AIUC-006')['runs_on'].update({'foundation': '2024-08-06'})),
    case('a version record of another model fails', 'neither uncertified nor a version record', lambda r, d: uc(r, 'AIUC-002')['runs_on'].update({'cloud-detection': 'KMOD-001-v2'})),
    case('a model the inventory does not link back fails', 'but the register links', lambda r, d: (uc(r, 'AIUC-002')['models'].append('person-detection'), uc(r, 'AIUC-002')['runs_on'].update({'person-detection': 'uncertified'}))),
    case('a retired use case still linking versions fails', 'still links model versions', lambda r, d: (retire(r, d), uc(r, 'AIUC-006').update(models=[]))),
]

failed = 0
for name, expect, reg, disc, record, tf, apps in CASES:
    code, out = run(reg, disc, record, tf, apps)
    ok = code == 0 if expect is None else (code != 0 and expect in out)
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '\n' + out))
if failed:
    sys.exit(f'{failed} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
