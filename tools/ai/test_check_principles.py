"""Prove check_principles.py refuses a broken responsible AI policy. GV-4.3.

Each case copies principles.yaml to a temporary directory, breaks one thing, and expects
the check to fail on the rule that covers it. The real register passes.
Run from the repository root: python tools/ai/test_check_principles.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = os.path.join(HERE, 'principles.yaml')
CASES = {
    'a principle with no commitment': ('    principle: Reliable\n', '    principle: Responsible\n', '(1)'),
    'a commitment with nothing behind it': ('    enforced_by: [AI-6.5, AI-9.1]\n', '', '(2)'),
    'an outcome the SADD does not hold': ('enforced_by: [AI-1.8, AI-8.7, ID-3.3]', 'enforced_by: [AI-1.8, AI-8.7, ID-3.99]', '(2)'),
    'a gap nobody holds': ('    gap: human-oversight\n', '    gap: nobody-owns-this\n', '(2)'),
    'a commitment with no test': ('    test: Reject a deployment with no certified thresholds or no drift alert against them\n', '', '(2)'),
    'a policy approved by the wrong body': ('  approved_by: Configuration Control Board\n', '  approved_by: The ML Team lead\n', '(3)'),
    'a policy approved after the clock': ('  approved: ', '  approved: 2099-01-01\n  old_approved: ', '(3)'),
    'a mapping run on an older policy': ("  policy_version: '1.0'", "  policy_version: '0.9'", '(4)'),
    'a mapping run before the SADD changed': ('  outcomes_digest: ', '  outcomes_digest: 0', '(4)'),
    'a curriculum that does not teach it': ('curricula: [secure-development, model-and-data, control-system-operation]',
                                            'curricula: [secure-development, service-desk, control-system-operation]', '(5)'),
}
# The fairness case removes one of two fairness commitments, so the other still covers
# the topic and the copy passes. Breaking both is the next case.
CASES['no commitment on fairness'] = ('    topic: fairness\n    commitment: Each detection', '    topic: accountability\n    commitment: Each detection', None)
CASES['fairness left out entirely'] = (('    topic: fairness\n    commitment: Each detection', '    topic: fairness\n    commitment: No model decides'),
                                       ('    topic: accountability\n    commitment: Each detection', '    topic: accountability\n    commitment: No model decides'), '(1)')


def run(case):
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, 'principles.yaml')
        shutil.copy(REG, p)
        if case:
            olds, news = (case[0], case[1]) if isinstance(case[0], tuple) else ((case[0],), (case[1],))
            t = open(p, encoding='utf-8').read()
            for old, new in zip(olds, news):
                assert t.count(old) == 1, f'the case no longer matches the register: {old!r}'
                t = t.replace(old, new)
            open(p, 'w', encoding='utf-8').write(t)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_principles.py'), p], capture_output=True, text=True, cwd=ROOT)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
if run(None).returncode:
    failures.append('the real register fails')
for name, case in CASES.items():
    r = run(case)
    if case[2] is None:
        if r.returncode:
            failures.append(f'{name}: expected a pass, since another commitment still covers the topic: {r.stdout}')
    elif r.returncode == 0 or case[2] not in r.stdout:
        failures.append(f'{name}: expected a {case[2]} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_principles.py passes the real register and behaves as expected on all {len(CASES)} copies')
