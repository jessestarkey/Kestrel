"""Check the model release risk scoring scheme. AI-6.5.1 to AI-6.5.3, under AISP Section 7.

The rules:
  (1) The scheme's weights cover every assurance level, are 5 below AL 4 and 10 at AL 4,
      and its referral limit is 10, as AISP Section 7 states. Points are rounded.
  (2) The red team points are AISP Section 7's, Medium 3 and Low 1, and the blocking
      severities are the certification register's must-fix list.
  (3) A signed not-applicable class scores more than a red-teamed one and less than a
      Medium finding, and an unsigned one blocks.
  (4) The disqualifying conditions are exactly the ones release_score.py raises, and only
      below-minimum and regression take an acceptance.
  (5) The fast path is never open to edge models or optimized artifacts, and it compares
      the model card's whole envelope.
  (6) The regression tolerance covers every class the robustness register defines, at two
      points in each metric's unit.
  (7) The gate script, its template job, and the registration refusal are in place: the
      template runs release_score.py, register_model.py refuses a version the score did
      not promote, and the registration example needs the score job.
  (8) AISP Section 7 links the register and traces the activities.

Run from the repository root: python tools/ai/check_release_score.py
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    y = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
    return {'reg': y('tools', 'ai', 'release-score.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'cert': y('tools', 'ai', 'certification.yaml'), 'aisp': read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'),
            'script': read('infra', 'pipeline', 'scripts', 'release_score.py'),
            'template': read('infra', 'pipeline', 'templates', 'certification.gitlab-ci.yml'),
            'registration': read('infra', 'pipeline', 'templates', 'inventory-registration.gitlab-ci.yml'),
            'register_model': read('infra', 'pipeline', 'scripts', 'register_model.py')}


def check(d):
    reg, errors = d['reg'], []
    inp = reg.get('inputs') or {}
    # (1)
    w = (inp.get('test_classes') or {}).get('weight') or {}
    if w != {1: 5, 2: 5, 3: 5, 4: 10}:
        errors.append(f'(1) the class weights {w} differ from AISP Section 7, 5 below AL 4 and 10 at AL 4')
    if reg.get('referral_limit') != 10:
        errors.append(f"(1) the referral limit {reg.get('referral_limit')} differs from AISP Section 7's 10")
    if not isinstance(reg.get('rounding'), int):
        errors.append('(1) the scheme rounds points to a set number of places')
    if (inp.get('test_classes') or {}).get('normalize') != 'gap' or not (inp.get('test_classes') or {}).get('worst_item'):
        errors.append('(1) class results are normalized to their gap and a class counts its worst item')
    # (2)
    rt = inp.get('red_team') or {}
    if rt.get('points') != {'Medium': 3, 'Low': 1}:
        errors.append(f"(2) the red team points {rt.get('points')} differ from AISP Section 7")
    if set(rt.get('block') or []) != set(d['cert']['red_team']['must_fix']):
        errors.append("(2) the blocking severities differ from the certification register's must-fix list")
    # (3)
    na = inp.get('not_applicable') or {}
    if not (isinstance(na.get('signed_untested'), (int, float)) and na.get('signed_red_teamed', 0) < na['signed_untested'] < 3) or na.get('unsigned') != 'block':
        errors.append('(3) a signed not-applicable class scores above a red-teamed one and below a Medium finding, and an unsigned one blocks')
    # (4)
    listed = {x.get('id'): x for x in reg.get('disqualifying') or []}
    raised = set(re.findall(r"block\('([a-z-]+)'", d['script'])) | set(re.findall(r"'rule': '([a-z-]+)'", d['script']))
    if set(listed) != raised:
        errors.append(f'(4) the register lists {sorted(set(listed) - raised)} that the gate never raises, or the gate raises {sorted(raised - set(listed))} the register omits')
    if {k for k, x in listed.items() if x.get('accepts')} != {'below-minimum', 'regression'}:
        errors.append('(4) only below-minimum and regression take an acceptance')
    # (5)
    fp = reg.get('fast_path') or {}
    if set(fp.get('never') or []) != {'edge', 'optimized'}:
        errors.append('(5) the fast path is never open to edge models or optimized artifacts')
    if set(fp.get('envelope_fields') or []) != {'architecture', 'data_sources', 'hyperparameters'}:
        errors.append("(5) the fast path compares the model card's whole envelope")
    # (6)
    tol = (reg.get('regression') or {}).get('tolerance') or {}
    for cls, c in d['rob']['classes'].items():
        want = 2 if 'points' in c['metric'] else 0.02
        if tol.get(cls) != want:
            errors.append(f'(6) {cls}: tolerance {tol.get(cls)}, not two points in its unit ({want})')
    # (7)
    if '.release-score:' not in d['template'] or 'release_score.py decide' not in d['template']:
        errors.append('(7) the certification template has no .release-score job running release_score.py')
    if "rs.get('decision') != 'promote'" not in d['register_model']:
        errors.append('(7) register_model.py must refuse a version the release score did not promote')
    if 'needs: [model-promote]' not in d['registration']:
        errors.append('(7) the registration example must need the release score job')
    # (8)
    if 'tools/ai/release-score.yaml' not in d['aisp'] or not all(a in d['aisp'] for a in ('AI-6.5.1', 'AI-6.5.2', 'AI-6.5.3')):
        errors.append('(8) AISP Section 7 must link the release score register and trace AI-6.5.1 to AI-6.5.3')
    return errors


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        sys.exit('\n'.join(errs))
    d = load_all()
    print(f"Release score scheme: {len(d['reg']['disqualifying'])} blocking conditions, referral above {d['reg']['referral_limit']}, and the gate and registration refusal in place")
