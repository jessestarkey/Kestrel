"""Prove check_drafts.py keeps a generated draft from counting as a model until a person
accepts it, and generate.py drafts by rule from the flow map. AP-1.4.6.

Each case writes a draft into a copy of the needed files under a temporary directory.
Run from the repository root: python tools/threat-models/test_check_drafts.py
"""
import os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import generate  # noqa: E402

FLOWS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'flows.yaml'), encoding='utf-8'))
IDS = generate.library_ids()
BASE = generate.draft(FLOWS, 'mt1-prod', 'llm-assistant', IDS, '2099-01-01')


def accepted(**kw):
    d = yaml.safe_load(yaml.safe_dump(BASE))
    d['draft'].update({'reviewed_by': 'Jordan Ellery', 'role': 'PMO ISSE', 'accepted': '2099-01-02',
                       'corrections': ['set each link protocol and data'], 'unresolved': []}, **kw)
    text = yaml.safe_dump(d, sort_keys=False).replace('TODO, for the reviewer', 'Confirmed')
    return text


def run(draft_text, model_extra=None):
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, 'threat-models'))
        shutil.copy(os.path.join(ROOT, 'threat-models', 'champions.yaml'), os.path.join(d, 'threat-models'))
        dr, md = os.path.join(d, 'tools', 'threat-models', 'drafts'), os.path.join(d, 'tools', 'threat-models', 'models')
        os.makedirs(dr)
        os.makedirs(md)
        open(os.path.join(dr, 'x.yaml'), 'w', encoding='utf-8').write(draft_text)
        if model_extra:
            open(os.path.join(md, 'm.yaml'), 'w', encoding='utf-8').write(model_extra)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_drafts.py'), d], capture_output=True, text=True).returncode
    finally:
        shutil.rmtree(d, ignore_errors=True)


raw = yaml.safe_dump(BASE, sort_keys=False)
CASES = {
    'an unreviewed draft passes as a draft': (raw, None, 0),
    'a draft accepted by the PMO ISSE passes': (accepted(), None, 0),
    'a draft accepted by a champion passes': (accepted(reviewed_by='Elena Brandt', role='champion'), None, 0),
    'a draft naming a register entry fails': (raw.replace('register: null', 'register: TM-099'), None, 1),
    'a draft accepted by the generator fails': (accepted(reviewed_by='tools/threat-models/generate.py', role='champion'), None, 1),
    'a draft accepted by someone not a champion fails': (accepted(reviewed_by='Notional Person', role='champion'), None, 1),
    'a draft accepted with no correction fails': (accepted(corrections=[]), None, 1),
    'a draft accepted with a TODO left fails': (accepted().replace('protocol: Confirmed', 'protocol: TODO, for the reviewer', 1), None, 1),
    'a draft accepted with an unresolved peer fails': (accepted(unresolved=['gateway']), None, 1),
    'a model spec carrying a draft block fails': (raw, 'draft: {generated_by: x}\nregister: TM-099\n', 1),
}
failures = [n for n, (t, m, want) in CASES.items() if run(t, m) != want]
me = 'llm-assistant-mt1-prod'
if me not in BASE['assets'] or not any(l['to'] == 'report-index-mt1-prod' for l in BASE['assets'][me]['links'].values()):
    failures.append('the generator did not resolve the assistant and its report index link from the flow map')
if 'analyst-portal-mt1-prod' not in BASE['assets']:
    failures.append('the generator did not add the ingress caller')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_drafts.py decides all {len(CASES)} cases as it should, and generate.py drafts from the flow map')
