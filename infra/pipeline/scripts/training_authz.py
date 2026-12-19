"""Build and judge the training platform's authorization matrix. AI-4.10.1 and AI-4.10.2,
under the api_tests section of infra/pipeline/training.yaml.

  matrix OUT
      Write every case: each control-plane operation as its owner, as an unauthenticated
      caller, and as an identity outside the owning team, and as its owner with each
      identifier it references swapped for one it does not own.
  judge MATRIX RESULTS OUT
      RESULTS maps each case ID to the HTTP status the platform returned. Write the
      findings: every refusal case the platform permitted, every case that returned a
      status nobody expected, and every case left unrun. The owner's own cases must
      succeed, or the run proves nothing and is refused. Exit 1 on any finding.
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(os.path.dirname(HERE), 'training.yaml')


def matrix(api):
    cases = []
    for op in api['operations']:
        for c in api['callers']:
            cases.append({'id': f"{op['id']}:{c['id']}", 'operation': op['id'], 'method': op['method'], 'path': op['path'],
                          'caller': c['id'], 'substitution': None, 'expect': c['expect']})
        for s in api['substitutions']:
            if s['reference'] in op.get('references', []):
                cases.append({'id': f"{op['id']}:owner:{s['reference']}", 'operation': op['id'], 'method': op['method'],
                              'path': op['path'], 'caller': 'owner', 'substitution': s['with'], 'expect': s['expect']})
    return cases


def judge(cases, results):
    findings = []
    for c in cases:
        got = results.get(c['id'])
        if got is None:
            findings.append({'case': c['id'], 'problem': 'not run'})
        elif c['expect'] == 'allow':
            if not 200 <= int(got) < 300:
                findings.append({'case': c['id'], 'problem': f'the owner was refused with {got}, so the matrix proves nothing'})
        elif 200 <= int(got) < 300:
            findings.append({'case': c['id'], 'problem': f'permitted with {got}', 'caller': c['caller'], 'substitution': c['substitution']})
        elif int(got) not in c['expect']:
            findings.append({'case': c['id'], 'problem': f'returned {got}, outside the expected {c["expect"]}'})
    return findings


def main(argv):
    api = yaml.safe_load(open(REG, encoding='utf-8'))['api_tests']
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    if argv[:1] == ['matrix'] and len(argv) == 2:
        json.dump(matrix(api), open(argv[1], 'w', encoding='utf-8'), indent=1)
        return 0
    if argv[:1] == ['judge'] and len(argv) == 4:
        findings = judge(load(argv[1]), load(argv[2]))
        json.dump(findings, open(argv[3], 'w', encoding='utf-8'), indent=1)
        if findings:
            print('The training platform authorization matrix has findings:', *(f"{f['case']}: {f['problem']}" for f in findings), sep='\n  ', file=sys.stderr)
            return 1
        print('Every refusal case was refused, and the owner succeeded')
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
