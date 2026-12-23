"""Check KESTREL's Certification to Field records. AI-6.1.1, AI-6.1.2, AI-6.3.1, AI-6.3.2,
AI-6.6.1, and AI-6.6.2, under AISP Section 7.

The rules:
  (1) The certifying reviewers are the model card register's, and the record names the
      teams a reviewer must be independent of, the ML Team among them.
  (2) The validation review derives its manifest from registers that exist, reads only
      the evaluation partitions retraining.yaml defines, and traces a sample of at least
      one figure a class.
  (3) The gate decides certify, certify with conditions, or reject, and a rejection goes
      back to testing.
  (4) Red team findings block at High and Critical, as AISP Section 7 sets, close only on
      the red team record's own retest, and only the government AO accepts anything above
      Very Low.
  (5) Rollback readiness names the AI-8.14 tools and the edge revert action, every
      mission criticality a candidate can carry has a committed recovery time, every
      rehearsal ends by reinstating, an agent's snapshot comes before its suspension, and
      the full serving configuration reverts.
  (6) Every candidate record names a known model or approved use cases, and its status
      agrees with its decisions: certified only when certification_gate.py would promote
      it, rejected only on a rejection.
  (7) The pipeline's certification-record job runs the gate, and AISP Section 7 points to
      the register.

Run from the repository root: python tools/ai/check_certification.py [certification.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import certification_gate as gate  # noqa: E402

CERT_ID = re.compile(r'^CERT-\d{4}-\d{3}$')
TEMPLATE = os.path.join('infra', 'pipeline', 'templates', 'certification.gitlab-ci.yml')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load_all():
    ctx = gate.load()
    ctx.update(cards=y('tools', 'ai', 'model-cards.yaml'), retraining=y('infra', 'pipeline', 'retraining.yaml'),
               actions=y('infra', 'response', 'threat-protection.yaml')['actions'],
               template=open(os.path.join(ROOT, TEMPLATE), encoding='utf-8').read(),
               aisp=open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n'))
    return ctx


def exists(p):
    return isinstance(p, str) and os.path.exists(os.path.join(ROOT, p))


def check(ctx):
    reg, errors = ctx['reg'], []
    # (1)
    if reg.get('reviewers') != ctx['cards']['certification_review']['reviewers']:
        errors.append("(1) the certifying reviewers differ from the model card register's")
    if 'ML Team' not in (reg.get('independent_of') or []):
        errors.append('(1) a reviewer is independent of the ML Team at least')
    # (2)
    vr = reg.get('validation_review') or {}
    m = vr.get('manifest') or {}
    if not exists(m.get('model')) or not m.get('use-case') or not all(exists(p) for p in m['use-case']):
        errors.append('(2) the manifest is derived from registers that exist')
    parts = [p['datastore'] for p in ctx['retraining']['evaluation']['partitions']]
    if sorted(vr.get('partitions') or []) != sorted(parts):
        errors.append(f'(2) the review reads the evaluation partitions retraining.yaml defines, {parts}')
    t = vr.get('trace') or {}
    if not isinstance(t.get('per_class'), int) or t['per_class'] < 1 or not 0 < (t.get('share') or 0) <= 1:
        errors.append('(2) the review traces at least one figure a class and a share between 0 and 1')
    # (3)
    g = reg.get('gate_decision') or {}
    if g.get('decisions') != ['certify', 'certify-with-conditions', 'reject'] or g.get('reject_to') != 'testing':
        errors.append('(3) the gate decides certify, certify-with-conditions, or reject, and a rejection returns to testing')
    # (4)
    rt = reg.get('red_team') or {}
    sec7 = ctx['aisp'].split('## 7.', 1)[1].split('\n## ', 1)[0]
    if set(rt.get('must_fix') or []) != {'Critical', 'High'} or 'red team finding rated High or Critical' not in sec7:
        errors.append('(4) findings block at High and Critical, as AISP Section 7 sets')
    if rt.get('closure') != ctx['rt']['tracking']['retest'] or not exists(rt.get('record')):
        errors.append("(4) a closure rests on the red team record's own retest of the original path and a variant")
    if rt.get('pmo_isse_up_to') != 'Very Low' or not exists(rt.get('acceptances')):
        errors.append('(4) the PMO ISSE accepts up to Very Low, and the government AO above it, in the acceptance register')
    # (5)
    rr = reg.get('rollback_readiness') or {}
    tools = rr.get('tools') or {}
    for k in ('rollback', 'switch', 'snapshot'):
        if not exists(tools.get(k)):
            errors.append(f'(5) the {k} tool is the one AI-8.14 built, and it exists')
    if tools.get('edge') != ctx['ks']['rollback']['edge']['revert_action'] or tools.get('edge') not in ctx['actions']:
        errors.append("(5) the edge revert is the rollback register's response action")
    mins = ctx['ks']['rollback']['recovery_minutes']
    crits = {(ctx['models'].get(mm) or {}).get('mission_criticality') for mm in ctx['models']} | \
            {u['criticality'].lower().replace(' ', '-') for u in ctx['rob']['use_cases']}
    for c in sorted(x for x in crits if x):
        if not isinstance(mins.get(c), (int, float)):
            errors.append(f'(5) {c}: has no committed recovery time in kill-switch.yaml')
    steps = rr.get('steps') or {}
    for k in ('cloud-model', 'use-case', 'agent', 'edge-model'):
        if not steps.get(k) or steps[k][-1] != 'reinstate':
            errors.append(f'(5) the {k} rehearsal ends by reinstating out of safe mode')
    a = steps.get('agent') or []
    if 'snapshot' not in a or 'contain-suspended' not in a or a.index('snapshot') > a.index('contain-suspended'):
        errors.append("(5) an agent's session snapshot comes before its suspension")
    if not {'artifact', 'prompt_template', 'input_schema', 'feature_transformation'} <= set(rr.get('revert_set') or []):
        errors.append('(5) the full serving configuration reverts, never the weights alone')
    envs = rr.get('environments') or {}
    for k in ('cloud', 'edge'):
        e = envs.get(k) or {}
        if not e.get('representative') or (e.get('substitute') and not e.get('reason')):
            errors.append(f'(5) the {k} rehearsal names its environment, and any substitute its reason')
    # (6)
    seen = set()
    approved = {u['id'] for u in ctx['inv']['use_cases'] if u.get('status') == 'approved'}
    for e in reg.get('candidates') or []:
        cid = e.get('id', '?')
        if not CERT_ID.match(cid) or cid in seen:
            errors.append(f'(6) {cid}: needs a unique CERT-YYYY-NNN identifier')
        seen.add(cid)
        c = e.get('candidate') or {}
        if c.get('kind') == 'model' and (ctx['models'].get(c.get('model')) or {}).get('origin') != 'first-party':
            errors.append(f'(6) {cid}: a model candidate is a first-party model in the inventory')
        if c.get('kind') not in ('model', 'use-case') or not c.get('use_cases') or set(c['use_cases']) - approved:
            errors.append(f'(6) {cid}: names a model or use-case candidate and approved use cases')
            continue
        if c['kind'] == 'use-case' and not gate.manifest(ctx, c):
            errors.append(f'(6) {cid}: a use-case candidate is a jailbreak and injection target')
        st = e.get('status')
        if st == 'certified':
            _, probs = gate.certifiable(e, ctx)
            errors += [f'(6) {cid}: is recorded certified, but {p}' for p in probs]
        elif st == 'rejected':
            if ((e.get('validation') or {}).get('decision') or {}).get('decision') != 'reject':
                errors.append(f'(6) {cid}: is recorded rejected with no rejection')
        elif st != 'open':
            errors.append(f'(6) {cid}: status is open, certified, or rejected')
    # (7)
    tpl = yaml.safe_load(ctx['template']) or {}
    job = tpl.get('.certification-record') or {}
    if not any('certification_gate.py certifiable' in str(line) for line in job.get('script') or []):
        errors.append('(7) the certification-record job runs certification_gate.py certifiable')
    rv = tpl.get('.validation-review') or {}
    if not any('certification_gate.py review' in str(line) for line in rv.get('script') or []):
        errors.append('(7) the validation-review job runs certification_gate.py review')
    if 'tools/ai/certification.yaml' not in sec7:
        errors.append('(7) AISP Section 7 does not point to tools/ai/certification.yaml')
    return errors


if __name__ == '__main__':
    ctx = load_all()
    if len(sys.argv) > 1:
        ctx['reg'] = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errs = check(ctx)
    if errs:
        sys.exit('Certification check failed:\n  ' + '\n  '.join(errs))
    c = ctx['reg']['candidates']
    print(f"Certification to Field: {len(c)} candidate record{'s' if len(c) != 1 else ''}, "
          f"{sum(e.get('status') == 'certified' for e in c)} certified")
