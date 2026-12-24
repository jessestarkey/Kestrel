"""Check the reproducibility validation register. AI-3.2.2, under AISP Section 6.

The rules:
  (1) Every field a reproduction is built from is a run record field, and none is a field
      the run itself produces, such as its metrics or its weights.
  (2) Every promotion-bound run is reproduced, the other signed runs are sampled at a
      share between 0 and 1, and the draw uses a key from Key Vault.
  (3) The seed input is named, and the reproduction environment sets the deterministic
      cuBLAS workspace.
  (4) Every tolerance is positive and no wider than 0.05, and the weights digest is
      reported rather than judged.
  (5) A divergence opens a finding with an owner and a due date of at most 30 days, and
      holds the original's Certification to Field.
  (6) Every recorded result names its original and reproduction runs, and a diverged
      result carries its findings.
  (7) AISP Section 6 states the sample share, the default tolerance, and that a divergence
      is never acceptable variance, and points to the register.

Run from the repository root: python infra/pipeline/check_reproduction.py
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import run_record  # noqa: E402

PRODUCED = {'run_id', 'metrics', 'model', 'started', 'ended', 'launched_by', 'hyperparameter_diff'}


def load():
    return {'reg': yaml.safe_load(open(os.path.join(HERE, 'reproduction.yaml'), encoding='utf-8')),
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()}


def check(d):
    reg, errors = d['reg'], []
    for f in reg.get('from_record') or []:
        if f not in run_record.SCHEMA:
            errors.append(f'(1) {f} is not a run record field')
        elif f in PRODUCED:
            errors.append(f'(1) {f} is produced by the run, so a reproduction cannot be built from it')
    s = reg.get('sample') or {}
    if s.get('promotion_bound') != 'all':
        errors.append('(2) every promotion-bound run is reproduced')
    if not 0 < float(s.get('other_signed_rate') or 0) <= 1:
        errors.append('(2) the other signed runs are sampled at a share between 0 and 1')
    if 'Key Vault' not in str(s.get('key', '')):
        errors.append('(2) the draw uses a key held in Key Vault')
    if not reg.get('seed_input') or (reg.get('environment') or {}).get('CUBLAS_WORKSPACE_CONFIG') not in (':4096:8', ':16:8'):
        errors.append('(3) the seed input is named and the reproduction sets a deterministic cuBLAS workspace')
    tol = reg.get('tolerance') or {}
    for name, v in [('default', tol.get('default')), *((tol.get('metrics') or {}).items())]:
        if not isinstance(v, (int, float)) or not 0 < v <= 0.05:
            errors.append(f'(4) tolerance {name} is positive and at most 0.05')
    if reg.get('weights_digest') != 'reported':
        errors.append('(4) the weights digest is reported, since GPU kernels may differ in the last bits')
    od = reg.get('on_divergence') or {}
    if not od.get('finding_to') or not isinstance(od.get('due_days'), int) or od['due_days'] > 30 or 'Certification to Field' not in str(od.get('holds', '')):
        errors.append("(5) a divergence opens a finding with an owner and a due date within 30 days, and holds the original's certification")
    for r in reg.get('results') or []:
        if not r.get('original') or not r.get('reproduction') or r.get('outcome') not in ('reproduced', 'diverged'):
            errors.append(f"(6) {r.get('original')}: names both runs and an outcome")
        elif r['outcome'] == 'diverged' and not r.get('findings'):
            errors.append(f"(6) {r['original']}: diverged with no findings")
    sec6 = d['aisp'].split('## 6.', 1)[1].split('\n## ', 1)[0] if '## 6.' in d['aisp'] else ''
    share = f"{float(s.get('other_signed_rate') or 0) * 100:g}%"
    for need in (f'a {share} sample', f"within {tol.get('default')} of the original", 'never acceptable variance', 'infra/pipeline/reproduction.yaml'):
        if need not in sec6:
            errors.append(f'(7) AISP Section 6 does not state "{need}"')
    return errors


if __name__ == '__main__':
    errs = check(load())
    if errs:
        print('Reproduction check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load()['reg']
    print(f"Reproduction: every promotion-bound run and {r['sample']['other_signed_rate']:.0%} of the rest, "
          f"{len(r['tolerance']['metrics'])} metric tolerances, {len(r.get('results') or [])} results recorded")
