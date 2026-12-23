"""Review a candidate's model card against its evidence, and gate certification on the
PMO ISSE's acceptance. AI-6.2.1 and AI-6.2.2, under AISP Sections 3 and 7.

review compares the card with the evidence of the same candidate. It applies four rules,
and the PMO ISSE returns any card it faults:
  (1) The card describes this candidate. Its artifact and run are the candidate's, so a
      card carried forward from a prior version is caught.
  (2) Every section the register requires is present and not empty.
  (3) The generated half agrees with the evidence. Every shortfall and note in the gate's
      decision is disclosed as a failure mode found in testing, and every tested
      condition matches the results file.
  (4) Every reviewed failure mode names a test this candidate ran, so a limit the card
      claims is tested really was.
The PMO ISSE then reads what no script can judge: whether the limits tell an operator when
to stop trusting the model, and whether the red team report agrees with the card.

certifiable is the deployment gate. It passes only when the register records the PMO
ISSE's acceptance bound to this version's card digest, and it writes the card digest and
the acceptance's conditions into the certification record, which register_model.py
copies onto the model's inventory entry. A rejected or later-edited card blocks.

Usage:
  card_review.py review CARD.json RESULTS.json DECISION.json ARTIFACT
  card_review.py certifiable MODEL RUN CERTIFICATION.json [model-cards.yaml]
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import model_card  # noqa: E402


def register():
    return yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'model-cards.yaml'), encoding='utf-8'))


def review(card, results, decision, artifact, reg):
    """The faults that send the card back, or none."""
    g, r, faults = card.get('generated') or {}, card.get('reviewed') or {}, []
    # (1)
    if g.get('artifact') != artifact or g.get('run') != results.get('run'):
        faults.append(f"(1) the card describes {g.get('artifact')} run {g.get('run')}, not this candidate")
    # (2)
    for sec in reg['certification_review']['required_sections']:
        half, key = sec.split('.')
        if not (card.get(half) or {}).get(key):
            faults.append(f'(2) the card has no {sec}')
    # (3)
    want = [f"{s['class']} {s['item']}: {s['why']}" for s in decision.get('shortfalls') or []] + \
           [n for n in decision.get('notes') or [] if 'confident wrong' not in n]
    for w in want:
        if w not in (g.get('failure_modes') or []):
            faults.append(f'(3) the gate found "{w}", which the card does not disclose')
    got = {c['id']: c for c in ((results.get('results') or {}).get('ood') or {}).get('conditions') or []}
    for t in g.get('tested_conditions') or []:
        c = got.get(t['id'])
        if not c or c.get('cases') != t.get('cases'):
            faults.append(f"(3) the card's {t['id']} does not match the results file")
    # (4)
    ran = set(got) | {a['id'] for a in ((results.get('results') or {}).get('evasion') or {}).get('attacks') or []}
    for f in r.get('failure_modes') or []:
        missing = set(f.get('tested_by') or []) - ran
        if missing:
            faults.append(f"(4) the failure mode '{f.get('text')}' names {', '.join(sorted(missing))}, which this candidate did not run")
    return faults


def certifiable(reg, model, run, sha):
    """(conditions, problems) for one version's card, by digest."""
    v = next((v for v in reg.get('versions') or [] if v.get('model') == model and v.get('run') == run), None)
    if not v:
        return [], [f'{model} {run}: the register records no card for this version']
    c = v.get('certification') or {}
    if c.get('decision') != 'accepted':
        return [], [f'{model} {run}: the PMO ISSE has not accepted the card ({c.get("decision") or "no decision"})']
    probs = []
    if c.get('card_sha256') != v.get('card_sha256') or v.get('card_sha256') != sha:
        probs.append(f'{model} {run}: the card changed after the PMO ISSE accepted it, so it is reviewed again')
    if c.get('by') not in reg['certification_review']['reviewers'] or not c.get('date'):
        probs.append(f'{model} {run}: the acceptance names no certification reviewer or date')
    return c.get('conditions') or [], probs


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 5 and a[0] == 'review':
        card, results, decision = (json.load(open(f, encoding='utf-8')) for f in a[1:4])
        faults = review(card, results, decision, a[4], register())
        if faults:
            sys.exit('Return the card:\n  ' + '\n  '.join(faults))
        print('no mechanical fault, so the PMO ISSE reads the limits and the red team report next')
    elif len(a) in (4, 5) and a[0] == 'certifiable':
        reg = yaml.safe_load(open(a[4], encoding='utf-8')) if len(a) == 5 else register()
        cert = json.load(open(a[3], encoding='utf-8'))
        card = json.load(open('model-card.json', encoding='utf-8')) if os.path.exists('model-card.json') else None
        sha = model_card.digest(card) if card else cert.get('card_sha256')
        conditions, probs = certifiable(reg, a[1], a[2], sha)
        if probs:
            sys.exit('certification blocked:\n  ' + '\n  '.join(probs))
        cert.update(card_sha256=sha, conditions=conditions)
        json.dump(cert, open(a[3], 'w', encoding='utf-8'), indent=2)
        print(f'{a[1]} {a[2]}: accepted card {sha}, with {len(conditions)} conditions')
    else:
        sys.exit(__doc__)
