"""Check production abuse monitoring. AI-9.4.1 and AI-9.4.2, under AISP Section 7.

The rules:
  (1) The register names every serving-layer detector the design combines: input
      validation, quota, extraction, content filtering, and output validation. Each names
      the outcome that owns it, its verdict, and the marker its record carries, and the
      marker is one the gateway policy or the gateway log writes.
  (2) Verdicts are keyed to the calling principal and its owning team.
  (3) Every escalation pattern names a detection that exists, with the severity the
      register gives it, and every runbook it names is one the IRP's runbooks hold. Every
      detection over the abuse verdicts is an escalation the register writes down.
  (4) Each abuse detection reads every detector's verdict, names the runbook it starts
      from, and has a drilldown that brings back the principal's or team's records.
  (5) The handoff goes to a queue routing.yaml holds, under the IRP, and the evidence list
      carries the query history, the quota refusals, and the filter refusals.
  (6) AISP Section 7 points to the register.

Run from the repository root: python infra/detection/check_ai_abuse.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NEED = {'input-validation', 'quota', 'extraction', 'content-filter', 'output-guard'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    return {'reg': y('infra', 'detection', 'ai-abuse.yaml'), 'dets': y('infra', 'splunk', 'detections', 'ai-abuse.yaml')['detections'],
            'runbooks': y('infra', 'response', 'runbooks.yaml')['runbooks'], 'routing': y('infra', 'splunk', 'routing.yaml'),
            'policy': text('infra', 'landing-zone', 'ai-gateway', 'policies', 'model.xml.tftpl'),
            'aisp': text('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')}


def check(d):
    errors, reg = [], d['reg']
    dets = {x['name']: x for x in d['dets']}
    # (1)
    ids = {x.get('id') for x in reg.get('detectors') or []}
    for m in sorted(NEED - ids):
        errors.append(f'(1) the register does not combine the {m} detector')
    for x in reg.get('detectors') or []:
        if not x.get('owner') or not x.get('verdict') or not x.get('marker'):
            errors.append(f"(1) {x.get('id')}: names its owning outcome, its verdict, and its marker")
        elif not x['marker'].startswith(('ResponseCode', 'BackendResponseCode')) and x['marker'] not in d['policy']:
            errors.append(f"(1) {x.get('id')}: the gateway policy writes no \"{x['marker']}\" record")
    # (2)
    if reg.get('keys') != ['caller', 'owner']:
        errors.append('(2) verdicts are keyed to the principal and its owning team')
    # (3)
    books = {r['id'] for r in d['runbooks']}
    named = set()
    for e in reg.get('escalation') or []:
        x = dets.get(e.get('detection'))
        named.add(e.get('detection'))
        if not x:
            errors.append(f"(3) {e.get('id')}: names {e.get('detection')}, which no detection raises")
            continue
        if x.get('severity') != e.get('severity'):
            errors.append(f"(3) {e.get('id')}: its detection's severity is {x.get('severity')}, not {e.get('severity')}")
        for b in (e.get('runbooks') or {}).values():
            if b not in books:
                errors.append(f'(3) {e.get("id")}: names runbook {b}, which the IRP does not hold')
        if not e.get('pattern'):
            errors.append(f"(3) {e.get('id')}: writes its pattern down")
    for n in sorted(set(dets) - named):
        errors.append(f'(3) {n}: is not an escalation the register writes down')
    # (4)
    for n, x in dets.items():
        q = x.get('search', '')
        for marker in ('input refused for', 'extraction caller', 'output caller', 'ResponseCode=429', 'BackendResponseCode=400'):
            if marker not in q:
                errors.append(f'(4) {n}: does not read {marker}')
        if 'runbook=' not in q:
            errors.append(f'(4) {n}: names no runbook')
        dd = (x.get('drilldown') or {}).get('search', '')
        if 'ApiManagementGatewayLogs' not in dd or '$' not in dd:
            errors.append(f'(4) {n}: its drilldown does not bring back the gateway records')
    # (5)
    h = reg.get('handoff') or {}
    if h.get('queue') not in (d['routing'].get('queues') or {}) or 'IRP' not in str(h.get('process')) or not h.get('cssp'):
        errors.append('(5) the handoff goes to a defined queue under the IRP, with the CSSP able to see it')
    ev = ' '.join(reg.get('evidence') or []).lower()
    for need in ('query history', 'quota', 'content filter'):
        if need not in ev:
            errors.append(f'(5) the evidence handed over lacks the {need}')
    # (6)
    sec7 = d['aisp'].split('## 7.', 1)[1].split('\n## ', 1)[0]
    if 'infra/detection/ai-abuse.yaml' not in sec7:
        errors.append('(6) AISP Section 7 does not point to infra/detection/ai-abuse.yaml')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('Production abuse monitoring check failed:\n  ' + '\n  '.join(errs))
    print(f"Production abuse monitoring: {len(d['reg']['detectors'])} detectors combined per principal and team, "
          f"{len(d['reg']['escalation'])} escalation patterns, each with its runbook")
