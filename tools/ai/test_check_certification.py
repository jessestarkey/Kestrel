"""Tests for check_certification.py and infra/pipeline/scripts/certification_gate.py. AI-6.1.1,
AI-6.1.2, AI-6.3.1, AI-6.3.2, AI-6.6.1, and AI-6.6.2.

The committed register must pass. Two sound notional records, dated in 2099 so no case
depends on the demo clock, must pass as certified: a first version of the cloud detection
model and the mission-planning agent's configuration with an accepted High finding. Each
broken copy must fail with the rule it breaks. The validation review and the rollback
cutover are tested on their own fixtures, through the real rollback.py.
Run from the repository root: python tools/ai/test_check_certification.py
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_certification as c  # noqa: E402
import certification_gate as gate  # noqa: E402

REAL = c.load_all()
SUB = 'ML Dev/Test, since the ML stage cluster is not built under PLAT-1242'
IND = {'from': ['ML Team', 'Mission Team 1', 'Mission Team 2', 'Platform Team', 'Data Team'], 'limits': 'The PMO ISSE reads the ML Team disclosures and does not rerun the suites'}
MODEL = {
    'id': 'CERT-2099-001',
    'candidate': {'kind': 'model', 'model': 'cloud-detection', 'version': '1', 'run': 'RUN-2099-001',
                  'artifact': 'artifactory.kestrel.mil/ml-models/cloud-detection@sha256:' + 'a' * 64, 'use_cases': ['AIUC-002']},
    'entered': '2099-01-02', 'baseline': 'f' * 40,
    'validation': {'report': {'version': 1, 'sha256': 'b' * 64},
                   'review': {'by': 'Jordan Ellery', 'date': '2099-01-10', 'faults': [], 'traced': []},
                   'decision': {'decision': 'certify-with-conditions', 'by': 'Jordan Ellery', 'date': '2099-01-11', 'report_sha256': 'b' * 64,
                                'independence': IND, 'conditions': ['Every detection goes to the analyst queue'], 'reasons': 'Notional'}},
    'red_team': {'population': [], 'verified': [], 'signoff': {'by': 'Jordan Ellery', 'date': '2099-01-12', 'decisions': []}},
    'rollback': {'rehearsal': {'setting': 'cloud', 'environment': 'ML Dev/Test', 'substitution': SUB, 'date': '2099-01-09', 'by': 'An ML cluster administrator',
                               'first_version': True, 'steps': ['automatic-trip', 'manual-trip', 'reinstate'], 'switches': ['kill-ai-detection-inference'], 'safe_mode_minutes': 3},
                 'signoff': {'by': 'Jordan Ellery', 'date': '2099-01-12', 'committed_minutes': 10, 'decision': 'ready', 'substitution': SUB}},
    'status': 'certified',
}
AGENT = {
    'id': 'CERT-2099-002',
    'candidate': {'kind': 'use-case', 'version': 'PRM-003 v1 on foundation 2024-11-20', 'use_cases': ['AIUC-005']},
    'entered': '2099-01-02', 'baseline': 'f' * 40,
    'validation': copy.deepcopy(MODEL['validation']),
    'red_team': {'population': ['RTF-2099-001'], 'verified': [],
                 'signoff': {'by': 'Teresa Quinlan', 'date': '2099-01-12', 'decisions': [{'finding': 'RTF-2099-001', 'decision': 'accepted', 'acceptance': 'ACC-2099-001'}]}},
    'rollback': {'rehearsal': {'setting': 'cloud', 'environment': 'ML Dev/Test', 'substitution': SUB, 'date': '2099-01-09', 'by': 'Mission Team 2 operator',
                               'steps': ['snapshot', 'contain-suspended', 'manual-trip', 'reinstate'], 'switches': ['contain-planning-agent', 'kill-planning-agent'], 'safe_mode_minutes': 2},
                 'signoff': {'by': 'Jordan Ellery', 'date': '2099-01-12', 'committed_minutes': 5, 'decision': 'ready', 'substitution': SUB}},
    'status': 'certified',
}
FINDING = {'id': 'RTF-2099-001', 'exercise': 'RT-2029-01', 'kind': 'attack', 'use_cases': ['AIUC-005'], 'severity': 'High', 'owner': 'Mission Team 2', 'status': 'open'}
ACC = {'id': 'ACC-2099-001', 'status': 'granted', 'decided': '2099-01-05', 'expires': '2099-12-31', 'source': {'kind': 'Assessment finding', 'ref': 'RTF-2099-001'},
       'granted_by': 'AO', 'blocks': 'Mission Team 2', 'rating': 'Low', 'extensions': []}


def sound():
    d = copy.deepcopy(REAL)
    d['reg']['candidates'] = [copy.deepcopy(MODEL), copy.deepcopy(AGENT)]
    d['rt']['findings'] = [copy.deepcopy(FINDING)]
    d['acceptances']['ACC-2099-001'] = copy.deepcopy(ACC)
    return d


def rec(d, cid):
    return next(e for e in d['reg']['candidates'] if e['id'] == cid)


CASES = {
    'reviewers that differ from the card register': (lambda d: d['reg'].update(reviewers=['Jordan Ellery']), '(1)'),
    'a partition the evaluation environment lacks': (lambda d: d['reg']['validation_review'].update(partitions=['evaluation_holdout', 'training']), 'evaluation partitions'),
    'no figure traced': (lambda d: d['reg']['validation_review']['trace'].update(per_class=0), 'at least one figure'),
    'a rejection that opens an acceptance': (lambda d: d['reg']['gate_decision'].update(reject_to='acceptance'), '(3)'),
    'Medium findings blocking': (lambda d: d['reg']['red_team'].update(must_fix=['Critical', 'High', 'Medium']), 'High and Critical'),
    'a closure on one retest': (lambda d: d['reg']['red_team'].update(closure=['original']), 'own retest'),
    'a new rollback tool': (lambda d: d['reg']['rollback_readiness']['tools'].update(rollback='tools/ai/rollback2.py'), 'rollback tool'),
    'a rehearsal left in safe mode': (lambda d: d['reg']['rollback_readiness']['steps'].update(**{'use-case': ['manual-trip']}), 'reinstating'),
    'a suspension before the snapshot': (lambda d: d['reg']['rollback_readiness']['steps'].update(agent=['contain-suspended', 'snapshot', 'manual-trip', 'reinstate']), 'snapshot comes before'),
    'weights alone reverting': (lambda d: d['reg']['rollback_readiness'].update(revert_set=['artifact']), 'weights alone'),
    'a duplicate record': (lambda d: d['reg']['candidates'].append(copy.deepcopy(MODEL)), 'unique'),
    'a vendor model as a model candidate': (lambda d: rec(d, 'CERT-2099-001')['candidate'].update(model='foundation'), 'first-party'),
    'a retired or unknown use case': (lambda d: rec(d, 'CERT-2099-001')['candidate'].update(use_cases=['AIUC-099']), 'approved use cases'),
    'a certification with no gate decision': (lambda d: rec(d, 'CERT-2099-001')['validation'].pop('decision'), 'no gate decision'),
    'a decision on another report version': (lambda d: rec(d, 'CERT-2099-001')['validation']['decision'].update(report_sha256='c' * 64), 'report version'),
    'independence asserted without limits': (lambda d: rec(d, 'CERT-2099-001')['validation']['decision'].update(independence={'from': IND['from']}), 'independence'),
    'a decision by a member of the ML Team': (lambda d: rec(d, 'CERT-2099-001')['validation']['decision'].update(by='Ingrid Solberg'), 'certifying reviewer'),
    'conditions missing from a conditional certification': (lambda d: rec(d, 'CERT-2099-001')['validation']['decision'].update(conditions=[]), 'names its conditions'),
    'a faulted report certified': (lambda d: rec(d, 'CERT-2099-001')['validation']['review'].update(faults=['(2) ood: no result']), 'returned, not certified'),
    'a rejection recorded as certified': (lambda d: rec(d, 'CERT-2099-001')['validation']['decision'].update(decision='reject'), 'rejected and returns to testing'),
    'a rejected status with no rejection': (lambda d: rec(d, 'CERT-2099-001').update(status='rejected'), 'no rejection'),
    'a finding missing from the population': (lambda d: rec(d, 'CERT-2099-002')['red_team'].update(population=[]), 'not in its population'),
    'a High finding neither closed nor accepted': (lambda d: rec(d, 'CERT-2099-002')['red_team']['signoff'].update(decisions=[]), 'must-fix finding'),
    'an acceptance that has expired': (lambda d: d['acceptances']['ACC-2099-001'].update(expires='2099-01-06'), 'must-fix finding'),
    'an acceptance for another finding': (lambda d: d['acceptances']['ACC-2099-001']['source'].update(ref='RTF-2099-009'), 'another finding'),
    'an acceptance by the blocked team': (lambda d: d['acceptances']['ACC-2099-001'].update(granted_by='Mission Team 2'), 'team it blocks'),
    'a Low acceptance by the PMO ISSE': (lambda d: d['acceptances']['ACC-2099-001'].update(granted_by='PMO ISSE'), 'government AO'),
    'a closure on a description': (lambda d: (d['rt']['findings'][0].update(status='open'), rec(d, 'CERT-2099-002')['red_team'].update(verified=[{'finding': 'RTF-2099-001', 'basis': 'retest'}]),
                                              rec(d, 'CERT-2099-002')['red_team']['signoff'].update(decisions=[{'finding': 'RTF-2099-001', 'decision': 'closed'}])), 'failed reproduction'),
    'a retest on an earlier version': (lambda d: (d['rt']['findings'][0].update(status='closed', retest={'by': 'red team', 'original': 'failed', 'variant': 'failed', 'version': 'PRM-003 v0'}),
                                                  rec(d, 'CERT-2099-002')['red_team'].update(verified=[{'finding': 'RTF-2099-001', 'basis': 'retest'}]),
                                                  rec(d, 'CERT-2099-002')['red_team']['signoff'].update(decisions=[{'finding': 'RTF-2099-001', 'decision': 'closed'}])), 'on this version'),
    'a compensating closure with no measurement': (lambda d: rec(d, 'CERT-2099-002')['red_team'].update(verified=[{'finding': 'RTF-2099-001', 'basis': 'compensating'}]), 'measured to block'),
    'a red team sign-off by the owning team': (lambda d: rec(d, 'CERT-2099-002')['red_team']['signoff'].update(by='Mission Team 2'), 'certifying reviewer'),
    'an agent rehearsed without its snapshot': (lambda d: rec(d, 'CERT-2099-002')['rollback']['rehearsal'].update(steps=['contain-suspended', 'manual-trip', 'reinstate']), 'did not exercise snapshot'),
    'a rehearsal that never reinstated': (lambda d: rec(d, 'CERT-2099-001')['rollback']['rehearsal'].update(steps=['automatic-trip', 'manual-trip']), 'did not exercise reinstate'),
    'a rehearsal in an unlisted environment': (lambda d: rec(d, 'CERT-2099-001')['rollback']['rehearsal'].update(environment='A laptop'), 'representative environment'),
    'a substitution left unrecorded': (lambda d: rec(d, 'CERT-2099-001')['rollback']['rehearsal'].pop('substitution'), 'recorded with its reason'),
    'a switch the tool cannot flip': (lambda d: rec(d, 'CERT-2099-002')['rollback']['rehearsal'].update(switches=['kill-everything']), 'kill_switch.py can flip'),
    'no safe-mode time': (lambda d: rec(d, 'CERT-2099-001')['rollback']['rehearsal'].pop('safe_mode_minutes'), 'safe_mode_minutes'),
    'a slow safe mode signed ready': (lambda d: rec(d, 'CERT-2099-002')['rollback']['rehearsal'].update(safe_mode_minutes=9), 'exceeds the committed time'),
    'a sign-off against a looser time': (lambda d: rec(d, 'CERT-2099-002')['rollback']['signoff'].update(committed_minutes=10), 'not the committed 5'),
    'a not-ready candidate certified': (lambda d: rec(d, 'CERT-2099-001')['rollback']['signoff'].update(decision='not-ready'), 'withholds promotion'),
    'a sign-off that drops the substitution': (lambda d: rec(d, 'CERT-2099-001')['rollback']['signoff'].update(substitution=''), 'records the environment substitution'),
    'a gate job that skips the gate': (lambda d: d.update(template=d['template'].replace('certification_gate.py certifiable', 'true')), 'certification-record job'),
    'an AISP that drops the register': (lambda d: d.update(aisp=d['aisp'].replace('tools/ai/certification.yaml', 'x')), 'AISP Section 7'),
}


def report_cases():
    """The validation report review, on a report whose every figure is traced."""
    fails, d = [], sound()
    cand = MODEL['candidate']
    al = gate.level(d, cand)
    sources, classes = {}, {}
    for cls in gate.manifest(d, cand):
        art = {'run': 'RUN-2099-001', 'results': {cls: {'attacks': [{'id': f'{cls}-{i}', 'rate': 0.01 * i} for i in range(1, 4)]}}}
        sources[f'sha-{cls}'] = art
        classes[cls] = {'source': {'id': f'{cls}-results', 'sha256': f'sha-{cls}'}, 'partition': 'evaluation_adversarial',
                        'thresholds': list(d['rob']['thresholds'][al][cls]),
                        'figures': [{'item': f'{cls}-{i}', 'value': 0.01 * i, 'key': ['results', cls, 'attacks', f'{cls}-{i}', 'rate']} for i in range(1, 4)]}
    report = {'candidate': {k: cand[k] for k in ('kind', 'model', 'version', 'artifact', 'use_cases')}, 'classes': classes}
    faults, traced = gate.review(report, cand, d, sources)
    if faults or len(traced) != 3 * len(classes):
        fails.append(f'review: a sound report fails or is not fully traced: {faults}')
    broken = {
        'another version': (lambda r, s: r['candidate'].update(version='0'), '(1)'),
        'a class left out': (lambda r, s: r['classes'].pop('ood'), 'missing coverage'),
        'a source named without a digest': (lambda r, s: r['classes']['evasion']['source'].pop('sha256'), 'by digest'),
        'figures from a training snapshot': (lambda r, s: r['classes']['evasion'].update(partition='train_2099'), 'evaluation partition'),
        'thresholds looser than the baseline': (lambda r, s: r['classes']['evasion'].update(thresholds=[0.5, 0.4]), 'baseline'),
        'a figure that differs from its source': (lambda r, s: r['classes']['poisoning']['figures'][0].update(value=0.0), '(4)'),
    }
    for name, (edit, want) in broken.items():
        r, s = copy.deepcopy(report), copy.deepcopy(sources)
        edit(r, s)
        got, _ = gate.review(r, cand, d, s)
        if not any(want in f for f in got):
            fails.append(f'review: {name}: expected {want!r}, got {got}')
    return fails


def cutover_cases():
    """A second version's rollback, held to rollback.py's own plan."""
    fails, d = [], sound()
    d['models']['cloud-detection']['versions'] = [{'version': '1', 'environments': ['cloud'], 'artifact': 'artifactory.kestrel.mil/ml-models/cloud-detection@sha256:' + 'd' * 64,
                                                   'serving_config': {'kind': 'kserve-inferenceservice', 'sha256': 'e' * 64}}]
    e = copy.deepcopy(MODEL)
    e['candidate']['version'] = '2'
    r = e['rollback']['rehearsal']
    r.pop('first_version')
    r.update(steps=['cutover', 'automatic-trip', 'manual-trip', 'reinstate'], live_side='blue', warm='1', registry=[{'version': '1', 'certified': True}], cutover_minutes=4,
             reverted={'parts': list(d['reg']['rollback_readiness']['revert_set']), 'artifact': d['models']['cloud-detection']['versions'][0]['artifact'],
                       'serving_config': d['models']['cloud-detection']['versions'][0]['serving_config']})
    if gate.rehearsal(e, d):
        fails.append(f'cutover: a sound second-version rehearsal fails: {gate.rehearsal(e, d)}')
    broken = {
        'a first version claimed with a prior version': (lambda x: x['rollback']['rehearsal'].update(first_version=True), 'not a first version'),
        'no cutover for a second version': (lambda x: x['rollback']['rehearsal'].update(steps=['automatic-trip', 'manual-trip', 'reinstate']), 'did not exercise cutover'),
        'a warm side holding another version': (lambda x: x['rollback']['rehearsal'].update(warm='0'), 'rollback.py refuses'),
        'a target withdrawn from the registry': (lambda x: x['rollback']['rehearsal'].update(registry=[{'version': '1', 'certified': False}]), 'rollback.py refuses'),
        'weights reverted alone': (lambda x: x['rollback']['rehearsal']['reverted'].update(parts=['artifact']), 'only part'),
        'another serving configuration restored': (lambda x: x['rollback']['rehearsal']['reverted'].update(serving_config={'kind': 'kserve-inferenceservice', 'sha256': '0' * 64}), 'prior certified set'),
        'no cutover time': (lambda x: x['rollback']['rehearsal'].pop('cutover_minutes'), 'cutover_minutes'),
    }
    for name, (edit, want) in broken.items():
        x = copy.deepcopy(e)
        edit(x)
        got = gate.rehearsal(x, d)
        if not any(want in p for p in got):
            fails.append(f'cutover: {name}: expected {want!r}, got {got}')
    slow = copy.deepcopy(e)
    slow['rollback']['rehearsal']['cutover_minutes'] = 12
    if not any('exceeds the committed time' in p for p in gate.readiness(slow, d)):
        fails.append('cutover: a cutover past the committed ten minutes is signed ready')
    return fails


def main():
    fails = []
    base = c.check(REAL)
    if base:
        fails.append('the committed register fails: ' + '; '.join(base))
    ok = c.check(sound())
    if ok:
        fails.append('the sound notional records fail: ' + '; '.join(ok))
    conds, probs = gate.certifiable(rec(sound(), 'CERT-2099-001'), sound())
    if probs or conds != MODEL['validation']['decision']['conditions']:
        fails.append(f'certifiable: a sound record is withheld or loses its conditions: {probs}')
    if not gate.certifiable(None, REAL)[1]:
        fails.append('certifiable: a candidate with no record is promoted')
    for name, (edit, expect) in CASES.items():
        d = sound()
        edit(d)
        errs = c.check(d)
        if not any(expect in e for e in errs):
            fails.append(f'{name}: expected {expect!r}, got {errs}')
    fails += report_cases() + cutover_cases()
    json.dumps(REAL['reg'], default=str)
    if fails:
        sys.exit('\n'.join(fails))
    print(f'certification: the register and two sound records pass, {len(CASES)} broken copies fail, '
          'and the review and cutover reject each broken fixture')


if __name__ == '__main__':
    main()
