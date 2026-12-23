"""Apply the privacy baseline at inference, and hold the serving path's records to what
the privacy assessment needs. AI-8.8.1 and AI-8.8.2, under tools/privacy/inference.yaml.

Two commands:
  check     holds inference.yaml to the baseline, the AI gateway, the logging schema, the
            PIA, the DMP, and Splunk's retention
  redact    the output guard's redact step, as a function: redact(api, principal, body,
            reg, deidentify) returns the body with each scanned field de-identified

The check's rules:
  (1) inference.yaml names the baseline's current version. Every principal the AI gateway
      admits has an entry, and no other does. Each input maps to a baseline category
      whose technique matches how it is applied, Presidio for removal-masking and nothing
      for none. A category kept under a requirement cites one that exists.
  (2) An input applied by Presidio scans a field, and one applied by nothing scans none.
      The guard refuses a request it cannot screen.
  (3) Every residual names its acceptance request.
  (4) Every serving-path record carries no content, and only personal elements the PIA's
      telemetry collection names. Its DMP class exists, and a security event log class
      is the one Splunk's retention implements: 12 months searchable, 30 months in all.
  (5) The gateway logs no request or response body, the logging library forbids prompts
      and completions, drift summaries keep no raw inputs, and the feedback path reads
      no logs.
  (6) The AI gateway policy sends every scanned API through the guard's redact path, and
      refuses when the guard does not answer.

Run from the repository root: python tools/privacy/inference.py check [inference.yaml]
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
APPLIED = {'presidio': 'removal-masking', 'none': 'none'}


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def inputs_by_principal(reg):
    return {p['principal']: p for p in reg.get('principals') or []}


def redact(api, principal, body, reg, deidentify):
    """The request body with every field its principal scans de-identified, and the count
    of fields changed. On the chat API the scanned fields are the messages of the named
    roles, and on the embedding API the input. Raises KeyError for a principal the file
    does not name, so the guard refuses it rather than passing it unscreened."""
    roles = {r for i in inputs_by_principal(reg)[principal]['inputs'] for r in i.get('scan') or []}
    out, changed = json.loads(json.dumps(body)), 0
    if not roles:
        return out, 0
    if 'messages' in out:
        for m in out['messages']:
            if m.get('role') in roles and isinstance(m.get('content'), str):
                new = deidentify(m['content'])
                changed += new != m['content']
                m['content'] = new
    elif 'input' in out and 'user' in roles:
        items = out['input'] if isinstance(out['input'], list) else [out['input']]
        new = [deidentify(x) if isinstance(x, str) else x for x in items]
        changed += sum(a != b for a, b in zip(items, new))
        out['input'] = new if isinstance(out['input'], list) else new[0]
    return out, changed


def months(retain):
    m = re.match(r'(\d+) months, (\d+) searchable', str(retain))
    return (int(m.group(1)), int(m.group(2))) if m else None


def check(reg, d):
    errors = []
    cats = {c['id']: c for c in d['req']['categories']}
    reqs = {r['id'] for r in d['req']['requirements']}
    # (1)
    if str(reg.get('baseline_version')) != str(d['req']['baseline']['version']):
        errors.append(f"(1) inference.yaml applies baseline {reg.get('baseline_version')}, but the approved baseline is {d['req']['baseline']['version']}")
    admitted = {c['principal'] for c in d['gateway']['callers']}
    named = set(inputs_by_principal(reg))
    for p in sorted(admitted ^ named):
        errors.append(f'(1) {p}: the gateway admits it and this file does not name it, or the reverse')
    for p in reg.get('principals') or []:
        for i in p.get('inputs') or []:
            c = cats.get(i.get('category'))
            if not c:
                errors.append(f"(1) {p['principal']}: category {i.get('category')} is not in the baseline")
            elif APPLIED.get(i.get('applied_by')) != c['technique']:
                errors.append(f"(1) {p['principal']}: {i.get('input')} is applied by {i.get('applied_by')}, but its category's technique is {c['technique']}")
            if i.get('retained_under') and i['retained_under'] not in reqs:
                errors.append(f"(1) {p['principal']}: {i.get('input')} is kept under {i['retained_under']}, which is not a requirement")
            # (2)
            if (i.get('applied_by') == 'presidio') != bool(i.get('scan')):
                errors.append(f"(2) {p['principal']}: {i.get('input')} scans a field exactly when Presidio applies to it")
    if reg.get('unscreened') != 'refuse':
        errors.append('(2) a request the guard cannot screen is refused')
    # (3)
    for r in reg.get('residuals') or []:
        if not re.fullmatch(r'SEC-\d{4}', str(r.get('acceptance_request'))):
            errors.append(f"(3) the residual '{r.get('what')}' names no acceptance request")
    # (4)
    pia = next((c for c in d['pia']['collections'] if c['id'] == 'telemetry'), {})
    rows = {r['row']: r for r in d['dmp']['retention']}
    for lg in reg.get('logs') or []:
        if lg.get('content') != 'none':
            errors.append(f"(4) {lg.get('store')}: a serving-path record carries no prompt, response, or passage")
        extra = set(lg.get('elements') or []) - set(pia.get('elements') or [])
        if extra:
            errors.append(f"(4) {lg.get('store')}: carries {sorted(extra)}, which the PIA's telemetry collection does not name")
        if not lg.get('need'):
            errors.append(f"(4) {lg.get('store')}: states why the privacy assessment needs it")
        row = rows.get((lg.get('dmp') or {}).get('row'))
        cls = next((c for c in (row or {}).get('classes') or [] if c['what'] == lg['dmp'].get('what')), None)
        if not cls:
            errors.append(f"(4) {lg.get('store')}: names DMP class {lg.get('dmp')}, which the DMP does not hold")
        elif lg['dmp']['row'] == 14:
            total, searchable = months(cls['retain']) or (0, 0)
            ret, lock = d['platform']['retention']['searchable_days'], d['platform']['immutable_copy']['object_lock']['retention_days']
            if abs(ret - searchable * 365 / 12) > 5 or abs(lock - total * 365 / 12) > 5:
                errors.append(f"(4) {lg.get('store')}: Splunk keeps {ret} days searchable and {lock} in all, not the DMP's {cls['retain']}")
    # (5)
    if re.search(r'body_bytes\s*=\s*[1-9]', d['gateway_tf']) or d['gateway_tf'].count('body_bytes') < 2:
        errors.append('(5) the AI gateway logs no request body on either side')
    if not {'prompt', 'completion', 'body'} <= set(d['schema'].get('forbidden') or []):
        errors.append('(5) the logging library forbids prompts, completions, and bodies')
    if 'never raw inputs' not in str((d['drift'].get('reference') or {}).get('retention')):
        errors.append('(5) drift summaries keep no raw inputs')
    if d['feedback'].get('logging_pipelines') != 'none':
        errors.append('(5) the feedback path reads no logs')
    # (6)
    pol = d['policy']
    for marker in ('pii-screen', 'Personal information screening is unavailable', 'guardRedact'):
        if marker not in pol:
            errors.append(f'(6) the gateway policy lacks {marker}')
    return errors


def load_all():
    return {'req': load('tools', 'privacy', 'requirements.yaml'), 'gateway': load('infra', 'network', 'ai-gateway.yaml'),
            'pia': load('tools', 'privacy', 'pia.yaml'), 'dmp': load('tools', 'dmp', 'dmp.yaml'),
            'platform': load('infra', 'splunk', 'platform.yaml'), 'schema': load('infra', 'logging', 'schema.yaml'),
            'drift': load('infra', 'model-monitoring', 'input-drift.yaml'), 'feedback': load('infra', 'pipeline', 'feedback.yaml'),
            'gateway_tf': text('infra', 'landing-zone', 'ai-gateway', 'main.tf'),
            'policy': text('infra', 'landing-zone', 'ai-gateway', 'policies', 'model.xml.tftpl')}


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] != 'check':
        sys.exit(__doc__)
    reg = yaml.safe_load(open(args[1] if len(args) > 1 else os.path.join(HERE, 'inference.yaml'), encoding='utf-8'))
    errs = check(reg, load_all())
    if errs:
        sys.exit('Inference privacy check failed:\n  ' + '\n  '.join(errs))
    print(f"Inference privacy: {len(reg['principals'])} principals mapped to the baseline, "
          f"{sum(1 for p in reg['principals'] for i in p['inputs'] if i['applied_by'] == 'presidio')} inputs redacted before the model, "
          f"and {len(reg['logs'])} serving-path records holding no content")
