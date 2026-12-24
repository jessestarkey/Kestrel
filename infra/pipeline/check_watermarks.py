"""Check the model watermark and release register. AI-8.11.2, under AISP Section 7.

The rules:
  (1) Every model that runs on an aircraft is watermarked, and every watermarked model is
      in the model register.
  (2) Every recipient was approved by a review board decision that exists.
  (3) The mark is an output-space trigger set, the attribution share sits above the
      ceiling for other recipients, and the trigger count is large enough that a match at
      the attribution share beats chance at the p-value limit even on two classes.
  (4) The durability tests cover quantization, fine-tuning, distillation, and pruning, and
      paraphrase is recorded as not applicable with its reason.
  (5) Every release names a watermarked model, an approved recipient, an artifact by
      digest, and a unique mark, kept the mark through every durability change, and cost
      no more clean accuracy than the limit.
  (6) Every certified candidate of a watermarked model has a release for its version.
  (7) AISP Section 7 states the trigger set, the durability changes, and the register.

Run from the repository root: python infra/pipeline/check_watermarks.py
"""
import math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import watermark  # noqa: E402

load_yaml = lambda *a: yaml.safe_load(open(os.path.join(ROOT, *a), encoding='utf-8'))  # noqa: E731


def load():
    return {'reg': load_yaml('infra', 'pipeline', 'watermarks.yaml'),
            'onboard': load_yaml('infra', 'crypto', 'onboard-models.yaml'),
            'inventory': load_yaml('infra', 'inventory', 'applications.yaml'),
            'board': load_yaml('tools', 'ai', 'board.yaml'),
            'certification': load_yaml('tools', 'ai', 'certification.yaml'),
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()}


def check(d):
    reg, errors = d['reg'], []
    models = set(reg.get('models') or [])
    for m in d['onboard'].get('models') or []:
        if m.get('id') not in models:
            errors.append(f"(1) {m.get('id')} runs on an aircraft but is not watermarked")
    known = set((d['inventory'].get('models') or {}).keys())
    for m in models:
        if m not in known:
            errors.append(f'(1) {m} is not in the model register')

    decisions = {x['id'] for x in d['board'].get('decisions') or []}
    recipients = {r['id'] for r in reg.get('recipients') or []}
    for r in reg.get('recipients') or []:
        if r.get('approved_by') not in decisions:
            errors.append(f"(2) recipient {r['id']} names no review board decision")

    m = reg.get('method') or {}
    if m.get('kind') != 'output-space trigger set' or 'before Certification to Field' not in str(m.get('embedded', '')):
        errors.append('(3) the mark is an output-space trigger set embedded before Certification to Field')
    if not m.get('others_at_most', 1) < m.get('attribute_at', 0) <= 1:
        errors.append('(3) the attribution share sits above the ceiling for other recipients')
    n = int(m.get('triggers_per_recipient') or 0)
    if n < 1 or watermark.p_value(math.ceil(m.get('attribute_at', 1) * n), n, 0.5) > float(m.get('max_p_value', 0)):
        errors.append(f'(3) {n} triggers cannot beat chance at the p-value limit on two classes')

    changes = ' '.join(x.get('change', '') for x in reg.get('durability') or []).lower()
    for need in ('quantization', 'fine-tuning', 'distillation', 'pruning'):
        if need not in changes:
            errors.append(f'(4) no durability test covers {need}')
    if not any(x.get('id') == 'WM-PARAPHRASE' and x.get('why') for x in reg.get('not_applicable') or []):
        errors.append('(4) paraphrase is recorded as not applicable with its reason')

    need = {x['id'] for x in reg.get('durability') or []}
    marks = set()
    for e in reg.get('releases') or []:
        rid = f"{e.get('model')} {e.get('version')} to {e.get('recipient')}"
        if e.get('model') not in models or e.get('recipient') not in recipients:
            errors.append(f'(5) {rid}: names a watermarked model and an approved recipient')
        if not re.fullmatch(r'sha256:[0-9a-f]{64}', str(e.get('artifact', ''))):
            errors.append(f'(5) {rid}: names its artifact by digest')
        if not re.fullmatch(r'[0-9a-f]{16}', str(e.get('mark', ''))) or e['mark'] in marks:
            errors.append(f'(5) {rid}: carries a unique mark')
        marks.add(e.get('mark'))
        dur = e.get('durability') or {}
        if need - set(dur) or any(dur[k] < m.get('attribute_at', 1) for k in need & set(dur)):
            errors.append(f'(5) {rid}: did not keep the mark through every durability change')
        if float(e.get('clean_accuracy_loss_points', 99)) > m.get('max_clean_accuracy_loss_points', 0):
            errors.append(f'(5) {rid}: costs more clean accuracy than the limit')

    released = {(e.get('model'), str(e.get('version'))) for e in reg.get('releases') or []}
    for c in d['certification'].get('candidates') or []:
        cand = c.get('candidate') or {}
        if c.get('status') == 'certified' and cand.get('model') in models and (cand.get('model'), str(cand.get('version'))) not in released:
            errors.append(f"(6) {c.get('id')}: certifies {cand.get('model')} version {cand.get('version')} with no watermark release")

    sec7 = d['aisp'].split('## 7.', 1)[1].split('\n## ', 1)[0] if '## 7.' in d['aisp'] else ''
    for need_text in ('trigger set', 'quantization', 'distillation', 'infra/pipeline/watermarks.yaml'):
        if need_text not in sec7:
            errors.append(f'(7) AISP Section 7 does not state "{need_text}"')
    return errors


if __name__ == '__main__':
    errs = check(load())
    if errs:
        print('Watermark check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load()['reg']
    print(f"Watermarks: {len(r['models'])} model(s), {len(r['recipients'])} recipient(s), {len(r['durability'])} durability tests, "
          f"{len(r.get('releases') or [])} release(s) issued")
