"""Check a merge request's change note. DI-2.2.1 to DI-2.2.3, under CMP Section 2.

templates/sia-intake.gitlab-ci.yml runs this on every merge request, after the
Security Impact Analysis intake. The merge request is the change record, so its
description must carry what a Change request in Jira Service Management carries:
  (1) An answer to each of the four impact questions in infra/jira/change.yaml, under
      its bold heading from the merge request template.
  (2) A test environment from the file's list, and a test result.
  (3) When the test environment is none, the exception and the extra verification the
      change gets after it lands.
The merge is refused until the note is complete. The parsed note is written to
change-note.json, kept with the merge request.

The templates release copies infra/jira/change.yaml beside this script. In this
repository it is read from its own place. Run in a job:
  python3 change_note.py
or check a description file directly, from the repository root:
  python3 change_note.py --file DESCRIPTION.md
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = re.compile(r'<!--.*?-->', re.S)


def load(path=None):
    for p in [path, os.path.join(HERE, 'change.yaml'),
              os.path.join(os.path.dirname(os.path.dirname(HERE)), 'jira', 'change.yaml')]:
        if p and os.path.exists(p):
            return yaml.safe_load(open(p, encoding='utf-8'))
    raise FileNotFoundError('change.yaml')


def answers(description):
    """Each bold heading in the description, with the text that follows it on its own line or lines."""
    text = PLACEHOLDER.sub('', description or '')
    out, current = {}, None
    for line in text.splitlines():
        m = re.match(r'\s*\*\*(.+?)\*\*\s*(.*)$', line)
        if m:
            current = m.group(1).strip().rstrip(':').strip()
            out[current] = m.group(2).strip()
        elif line.startswith('#'):
            current = None
        elif current and line.strip():
            out[current] = (out[current] + ' ' + line.strip()).strip()
    return out


def check(spec, description):
    """Rules (1) to (3). Returns the parsed note and a list of errors."""
    a = answers(description)
    errors = [f'the impact question "{q}" has no answer' for q in spec['impact_questions'] if not a.get(q)]
    envs = {e['id']: e for e in spec['test_environments']}
    env = a.get('Test environment', '').strip('` ').lower()
    if env not in envs:
        errors.append(f"the test environment must be one of {', '.join(envs)}")
    else:
        errors += [f'a change tested nowhere needs its {need.lower()}' for need in envs[env].get('requires', []) if not a.get(need)]
    if not a.get('Test result'):
        errors.append('the test result is empty')
    note = {'impact': {q: a.get(q, '') for q in spec['impact_questions']}, 'test_environment': env,
            'test_result': a.get('Test result', ''), 'test_exception': a.get('Test exception', ''),
            'extra_verification': a.get('Extra verification', '')}
    return note, errors


if __name__ == '__main__':
    spec = load()
    if sys.argv[1:2] == ['--file']:
        note, errors = check(spec, open(sys.argv[2], encoding='utf-8').read())
    else:
        from pipeline_guard import GitLab
        env = os.environ
        api = GitLab(env['CI_API_V4_URL'], env['PIPELINE_GUARD_TOKEN'])
        mr = api.get(f"/projects/{env['CI_PROJECT_ID']}/merge_requests/{env['CI_MERGE_REQUEST_IID']}")
        note, errors = check(spec, mr.get('description'))
        json.dump(note, open('change-note.json', 'w', encoding='utf-8'), indent=1)
    if errors:
        print('Change note incomplete:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    print(f"Change note complete, tested in {note['test_environment']}")
