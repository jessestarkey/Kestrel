"""Classify a merge request for Security Impact Analysis. GV-5.11.1, GV-5.11.3, and GV-5.11.4.

templates/sia-intake.gitlab-ci.yml runs this on every merge request. It reads the
paths the merge request changes, and classifies the change against
sia_classification.yaml:
  (1) The authorization elements it touches: the boundary, interconnections,
      information types, categorization, privacy, and control implementations.
  (2) Whether a standing class covers it. Only a change touching no element is a
      standard application release, classified by this job alone.
  (3) The reauthorization triggers its paths signal, which mark it potentially
      significant for the ISSM's decision.
  (4) The checks that verify its controls afterward, for the SIA record's Section 5.
A change outside every standing class fails the job until the merge request's
description cites an SIA record, such as SIA-2027-0001. The classification is written
to sia-intake.json, kept with the merge request.

It reads the merge request through the GitLab API with a read_api token. Run in a job:
  python3 sia_intake.py
or classify paths directly, from the repository root:
  python3 sia_intake.py --paths PATH [PATH ...] [--added PATH ...]
"""
import fnmatch, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'sia_classification.yaml'), encoding='utf-8'))


def matches(pattern, path):
    """CODEOWNERS matching: / anchors to the root, a trailing / matches a directory."""
    rel = '/' + path.lstrip('/')
    if pattern.startswith('/') and pattern.endswith('/'):
        return rel.startswith(pattern)
    if pattern.startswith('/'):
        return rel == pattern
    return fnmatch.fnmatch(os.path.basename(rel), pattern)


def classify(spec, changed, added=()):
    """Rules (1) to (4) for the changed paths, the added ones among them."""
    elements = sorted({e for e, pats in spec['elements'].items() for p in changed for pat in pats if matches(pat, p)})
    standing = 'application-release' if not elements else None
    triggers = []
    for t in spec['triggers']:
        s = t.get('signal') or {}
        if s.get('element') in elements or any(matches(s['added_under'], p) for p in added if 'added_under' in s):
            triggers.append(t['id'])
    verify = sorted({c for pat, checks in spec['verification'].items() for p in changed if matches(pat, p) for c in checks})
    return {'changed': sorted(changed), 'elements': elements, 'standing': standing,
            'potentially_significant': triggers, 'verify': verify, 'needs_record': standing is None}


def intake(api, env, spec):
    """Classify the pipeline's merge request, and require an SIA record where one is needed."""
    pid, iid = env['CI_PROJECT_ID'], env['CI_MERGE_REQUEST_IID']
    diffs = api.get(f'/projects/{pid}/merge_requests/{iid}/diffs')
    changed = {p for d in diffs for p in (d['old_path'], d['new_path'])}
    added = {d['new_path'] for d in diffs if d.get('new_file')}
    result = classify(spec, changed, added)
    description = api.get(f'/projects/{pid}/merge_requests/{iid}').get('description') or ''
    records = sorted(set(re.findall(spec['intake']['record_id'], description)))
    result['records'] = records
    errors = []
    if result['needs_record'] and not records:
        errors.append(f"!{iid} touches {', '.join(result['elements'])}, so its description must cite an SIA record "
                      f"from the {spec['intake']['request_type']} request type")
    return result, errors


if __name__ == '__main__':
    spec = load()
    if sys.argv[1:2] == ['--paths']:
        args = sys.argv[2:]
        cut = args.index('--added') if '--added' in args else len(args)
        print(json.dumps(classify(spec, args[:cut], args[cut + 1:]), indent=1))
        sys.exit(0)
    from pipeline_guard import GitLab
    env = os.environ
    result, errors = intake(GitLab(env['CI_API_V4_URL'], env['PIPELINE_GUARD_TOKEN']), env, spec)
    json.dump(result, open('sia-intake.json', 'w', encoding='utf-8'), indent=1)
    if errors:
        print('Security Impact Analysis intake refused:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    if result['standing']:
        print(f"Standard change, class {result['standing']}: no authorization element touched")
    else:
        print(f"Analyzed under {', '.join(result['records'])}: touches {', '.join(result['elements'])}")
        if result['potentially_significant']:
            print(f"Potentially significant, for the ISSM: {', '.join(result['potentially_significant'])}")
