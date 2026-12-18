"""Prove check_ai.py passes the real taxonomy and profiles, and rejects each broken copy.

Each case changes one thing in a deep copy of the taxonomy, the profiles, the use case
inventory, the catalog, the register, the backlog, or AISP Section 4, and must fail for
its own reason.
Run from the repository root: python tools/threat-models/test_check_ai.py
"""
import copy, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_ai  # noqa: E402

TAX = check_ai.load('threat-models', 'ai-taxonomy.yaml')
PROF = check_ai.load('threat-models', 'ai-profiles.yaml')
USES = check_ai.load('tools', 'ai', 'use-cases.yaml')
CAT = check_ai.load('tools', 'ai', 'catalog.yaml')
REG = check_ai.load('threat-models', 'register.yaml')
BACK = json.load(open(os.path.join(ROOT, 'threat-models', 'backlog.json'), encoding='utf-8'))
AISP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()


def prof(reg_id):
    return lambda d: next(p for p in d['prof']['profiles'] if p['register'] == reg_id)


def case(change):
    d = {'tax': copy.deepcopy(TAX), 'prof': copy.deepcopy(PROF), 'uses': copy.deepcopy(USES), 'catalog': copy.deepcopy(CAT),
         'register': copy.deepcopy(REG), 'backlog': copy.deepcopy(BACK), 'aisp': AISP}
    change(d)
    return d


def entry(d, rid):
    return next(e for e in d['register']['models'] if e['id'] == rid)


CASES = {
    'a rule in no class': (lambda d: d['tax']['classes']['operations']['rules'].remove('ai-unbounded-consumption'), 'belongs to 0 classes'),
    'a rule in two classes': (lambda d: d['tax']['classes']['inference']['rules'].append('ai-model-exfiltration'), 'belongs to 2 classes'),
    'a rule the engine does not have': (lambda d: d['tax']['classes']['evasion']['rules'].append('ai-made-up-rule'), 'not an AI rule of the engine'),
    'an ATLAS technique no rule cites': (lambda d: d['tax']['classes']['evasion']['atlas'].append('AML.T0020'), 'none of its rules cites'),
    'an unknown route': (lambda d: d['tax']['classes']['evasion'].update(route='the vendor'), 'known route'),
    'AISP Section 4 drops a standard element': (lambda d: d.update(aisp=AISP.replace('The consequence of a wrong output', 'What a wrong output does')), 'standard element'),
    'a use case with no profile': (lambda d: d['prof']['profiles'].remove(prof('TM-010')(d)), 'needs exactly one AI profile'),
    'an element left unanswered': (lambda d: prof('TM-006')(d)['elements'].pop('wrong_output'), 'does not answer wrong_output'),
    'an agent with no tools listed': (lambda d: prof('TM-009')(d).pop('agent'), 'must list each of its tools'),
    'agent tools on a model that calls none': (lambda d: prof('TM-010')(d).update(agent={'tools': [{'name': 'x', 'trust': 'y'}]}), 'answers no tool calls'),
    'a class ruled out with no reason': (lambda d: prof('TM-005')(d)['ruled_out'].update({'prompt-injection': 'n/a'}), 'with no reason'),
    'a class neither raised nor addressed': (lambda d: prof('TM-010')(d)['ruled_out'].pop('evasion'), 'neither rules it out nor opens a gap'),
    'a raised class ruled out': (lambda d: prof('TM-006')(d)['ruled_out'].update({'evasion': 'The detection model resists every perturbation it meets.'}), 'neither ruled out nor a gap'),
    'a gap on a cleared gate': (lambda d: (prof('TM-006')(d).update(gaps={'prompt-injection': {'owner': 'ML Team', 'ticket': 'PLAT-1315', 'due': '2029-03-31', 'severity': 'high'}}),
                                           prof('TM-006')(d)['ruled_out'].pop('prompt-injection')), 'gate cannot be cleared'),
    'a new dataset under a model': (lambda d: next(e for e in d['catalog']['entries'] if e['id'] == 'payload-vendor-reference')['used_by'].append('person-detection'),
                                    'goes back to the design gate'),
    'a use case that now reaches partners': (lambda d: next(u for u in d['uses']['use_cases'] if u['id'] == 'AIUC-004')['criteria']['reach'].append('partners'),
                                             'goes back to the design gate'),
    'a use case that now acts on its own': (lambda d: next(u for u in d['uses']['use_cases'] if u['id'] == 'AIUC-006')['criteria'].update(acts='autonomous'),
                                            'now acts as autonomous'),
    'a model no profile covers': (lambda d: d['uses']['models'].update({'new-model': 'A new model'}), 'covered by no AI threat model'),
    'an AI item with no route': (lambda d: next(i for i in d['backlog']['items'] if i['ticket'] == 'PLAT-1321').pop('routes'), 'its AI classes route to'),
    'a coverage gap not in the backlog': (lambda d: d['backlog'].update(items=[i for i in d['backlog']['items'] if i['ticket'] != 'PLAT-1327']), 'not a backlog item'),
}

failed = []
found = check_ai.check()
print(f"{'passed' if not found else 'FAILED'}: the real taxonomy and profiles {found if found else ''}")
failed += ['the real taxonomy'] if found else []
for label, (change, expect) in CASES.items():
    found = check_ai.check(**case(change))
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
