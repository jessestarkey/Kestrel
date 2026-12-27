"""Prove check_deploy.py rejects a broken deploy register or pipeline template.

Each case edits a copy of deploy.yaml or the landing zone template and expects the check
to fail on the copy.
Run from the repository root: python infra/landing-zone/test_check_deploy.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
REG = open(os.path.join(HERE, 'deploy.yaml'), encoding='utf-8').read()
TPL = open(os.path.join(INFRA, 'pipeline', 'templates', 'landing-zone.gitlab-ci.yml'), encoding='utf-8').read()
CASES = {
    'a root nobody says how to apply': ('reg', '  - { path: landing-zone/edge, applied_by: pipeline }\n', ''),
    'a Tier 0 root moved to the pipeline': ('reg', '  - { path: landing-zone/hub, applied_by: paw, reason: The hub', '  - { path: landing-zone/hub, applied_by: pipeline, reason: The hub'),
    'a workstation root with no reason': ('reg', '  - { path: identity/entra, applied_by: paw, reason: Entra ID itself, including Conditional Access and directory roles }', '  - { path: identity/entra, applied_by: paw }'),
    'a delegate role that can grant access': ('reg', '  Log Analytics Reader: 73c42c96-874c-492b-b04d-ab87d138a893\n', '  Log Analytics Reader: 73c42c96-874c-492b-b04d-ab87d138a893\n  Owner: 8e3af657-a8ff-443c-a75c-2fe8c4bcb635\n'),
    'a role a pipeline root assigns that is not delegated': ('reg', '  Azure Event Hubs Data Receiver: a638d3c7-ab3a-418d-83e6-5f17a39d4fde\n', ''),
    'an apply anyone can approve': ('reg', '  prevent_self_approval: true\n', '  prevent_self_approval: false\n'),
    'a template missing a pipeline root': ('tpl', 'landing-zone/vdi-images]', ']'),
    'a template that runs on any branch': ('tpl', '    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH && $CI_COMMIT_REF_PROTECTED == "true"\n', '    - if: $CI_PIPELINE_SOURCE == "merge_request_event"\n'),
    'a template with no policy gate': ('tpl', '    - conftest test /tmp/plan.json --policy infra/policy/opa --namespace main\n', ''),
    'an apply with no protected environment': ('tpl', '  environment:\n    name: landing-zone/$ROOT\n', ''),
    'an apply that skips the reviewed plan': ('tpl', 'apply -input=false plan.tfplan', 'apply -input=false -auto-approve'),
    'a Tier 0 state account with no copy in Arizona': ('reg', '  tier0: { from: stkestreltier0state, ', '  tier0: { from: none, '),
    'a state copy with no record filed': ('reg', '  record: evidence/RC/RC-2/RC-2.3/RC-2.3.2/state-copy-and-arizona-rebuild-2030-07.md\n', '  record: evidence/RC/RC-2/RC-2.3/RC-2.3.2/missing.md\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    reg, tpl = os.path.join(tmp, 'deploy.yaml'), os.path.join(tmp, 'landing-zone.gitlab-ci.yml')
    for name, (which, old, new) in CASES.items():
        src = REG if which == 'reg' else TPL
        assert src.count(old) == 1, f'{name}: the case no longer matches'
        open(reg, 'w', encoding='utf-8').write(REG.replace(old, new) if which == 'reg' else REG)
        open(tpl, 'w', encoding='utf-8').write(TPL.replace(old, new) if which == 'tpl' else TPL)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_deploy.py'), reg, tpl], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
