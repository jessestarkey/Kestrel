"""Prove check_applications.py rejects an inventory that breaks one of its rules.

Each case edits a copy of applications.yaml and runs the check on the copy.
Run from the repository root: python infra/inventory/test_check_applications.py
"""
import datetime, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'applications.yaml'), encoding='utf-8').read()
# A date after the demo clock, so the case stays in the future as the clock moves.
LATER = (datetime.date.fromisoformat(json.load(open(os.path.join(HERE, '..', '..', 'tools', 'clock.json'), encoding='utf-8'))['as_of']) + datetime.timedelta(days=30)).isoformat()
CASES = {
    # (1) and (2)
    'a duplicate Assets key': ('    assets: KAPP-113\n', '    assets: KAPP-112\n'),
    'a model with an application key': ('    assets: KMOD-002\n', '    assets: KAPP-120\n'),
    'an unknown lifecycle state': ('    assets: KAPP-114\n    origin: first-party\n    lifecycle: in development\n',
                                   '    assets: KAPP-114\n    origin: first-party\n    lifecycle: approved\n'),
    'an owner the tags do not allow': ('    assets: KAPP-114\n    origin: first-party\n    lifecycle: in development\n    name: Cloud detection\n    owner: ML\n',
                                       '    assets: KAPP-114\n    origin: first-party\n    lifecycle: in development\n    name: Cloud detection\n    owner: ML Team\n'),
    'mission criticality in words': ('    system: Documentation platform\n    host: Platform Prod, through the internal edge\n    mission_criticality: mission-essential\n',
                                     '    system: Documentation platform\n    host: Platform Prod, through the internal edge\n    mission_criticality: Mission essential\n'),
    'a record opened in the future': ('    opened: 2027-12-09\n', f'    opened: {LATER}\n'),
    # (3)
    'a segment with no recovery objective': ('    segment: Platform Prod\n    host: Platform Prod, working through GitLab\n',
                                             '    segment: Platform QA\n    host: Platform Prod, working through GitLab\n'),
    'an AI application rated unlike its use case': ('    host: ML Prod, with drafts to the operator approval queue\n    mission_criticality: mission-critical\n',
                                                    '    host: ML Prod, with drafts to the operator approval queue\n    mission_criticality: mission-support\n'),
    'a model rated below its use cases': ('    system: Mission data lake\n    mission_criticality: mission-essential\n',
                                          '    system: Mission data lake\n    mission_criticality: administrative\n'),
    'a threat model rating its application differently': ('    system: Documentation platform\n    host: Platform Prod, through the internal edge\n    mission_criticality: mission-essential\n',
                                                          '    system: Documentation platform\n    host: Platform Prod, through the internal edge\n    mission_criticality: mission-critical\n'),
    'no basis for mission criticality': ('    basis: It applies the data center\'s configuration, which Ansible in the source repository rebuilds, so its loss delays changes but stops no mission process\n', ''),
    'a system not in the baseline': ('    system: Vulnerability monitor\n', '    system: Vulnerability dashboard\n'),
    # (4)
    'custom code with no record': ('    intake: ai-coding-agent.yaml\n', '    intake: null\n'),
    'a fielded product with no intake record': ('    intake: panorama.yaml\n', '    intake: null\n'),
    'an approved request still proposed': ('    assets: KAPP-117\n    origin: first-party\n    lifecycle: in development\n',
                                           '    assets: KAPP-117\n    origin: first-party\n    lifecycle: proposed\n'),
    'a built application marked third-party': ('    assets: KAPP-118\n    origin: first-party\n', '    assets: KAPP-118\n    origin: third-party\n'),
    # (5)
    'fielded with no release facts': ('    assets: KAPP-113\n    origin: first-party\n    lifecycle: in development\n',
                                      '    assets: KAPP-113\n    origin: first-party\n    lifecycle: fielded\n'),
    'retired with no reason': ('    assets: KAPP-110\n    origin: third-party\n    lifecycle: fielded\n',
                               '    assets: KAPP-110\n    origin: third-party\n    lifecycle: retired\n'),
    # (6)
    'the wrong use case': ('    ai_use_case: AIUC-007\n', '    ai_use_case: AIUC-004\n'),
    'a model left out': ('  embedding:\n    assets: KMOD-005\n', '  embedding-retired:\n    assets: KMOD-005\n'),
    'a model listing a use case that does not use it': ('    use_cases: [AIUC-003]\n', '    use_cases: [AIUC-002]\n'),
    # (9)
    'a Splunk add-on its record does not list': ('      - { product: Corelight, version: recorded at installation }\n', ''),
    'an add-on with no version': ('      - { product: Infoblox, version: recorded at installation }\n', '      - { product: Infoblox }\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'applications.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches applications.yaml ({ORIG.count(old)} matches)'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_applications.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken inventories passed the check')
print(f'{len(CASES)} broken inventories rejected')
