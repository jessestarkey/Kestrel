"""Hold a high-risk merge request until a designated reviewer's adversarial review is on it. AP-2.10.1 and AP-2.10.2.

The adversarial-review job runs this on every merge request pipeline. It reads the change
against the criteria in adversarial-review.yaml beside it, by the paths it touches and
the lines it adds. When any criterion matches, it reads the merge request's approvals and
notes from GitLab and fails unless both of these hold:
  (1) a designated reviewer approved, who is not the merge request's author and does not
      sit in the authoring team
  (2) that reviewer left a review note in the record's format, naming every matched
      criterion, at least one attempt for each, settling each attempt as sound or as a
      finding, and settling each finding as fixed here or as a ticket. When the note
      says the reviewer read the AI adversarial analysis (AP-2.10.3), each criterion also
      needs an attempt the reviewer made independently, one that cites no AI lead
GitLab's approval policy already refuses an approval from anyone who committed to the
change, and merge_separation.py checks the same person by person before release.

The job re-runs after the review, and the merge waits for a passing pipeline. The result
is kept as adversarial-scope.json.

Run in a job: python3 adversarial_scope.py [adversarial-review.yaml]
"""
import fnmatch, json, os, re, subprocess, sys
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FINDING_ID = re.compile(r'ARF-\d{4}-\d{3,}')
AI_LEAD = re.compile(r'\bAI-\d+\b')
TICKET = re.compile(r'\bticket\s+[A-Z][A-Z0-9]+-\d+\b')


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


def path_matches(rel, pattern):
    """CODEOWNERS semantics for the forms the criteria use."""
    rel = rel.lstrip('/')
    if pattern.startswith('/'):
        return ('/' + rel).startswith(pattern) if pattern.endswith('/') else '/' + rel == pattern
    if pattern.endswith('/'):
        return pattern.rstrip('/') in rel.split('/')[:-1]
    return fnmatch.fnmatch(os.path.basename(rel), pattern)


def scope(changes, cfg):
    """{criterion id: [reasons]} for a change given as {path: [added lines]}."""
    out = {}
    for c in cfg['criteria']:
        pats = [re.compile(p) for p in c.get('content', [])]
        for path, added in changes.items():
            if any(path_matches(path, p) for p in c.get('paths', [])):
                out.setdefault(c['id'], []).append(f'touches {path}')
                continue
            for line in added:
                if any(p.search(line) for p in pats):
                    out.setdefault(c['id'], []).append(f'adds to {path}: {line.strip()[:80]}')
                    break
    return out


def parse_note(body, cfg):
    """The review record in a note, or None when the note is not one."""
    rec = cfg['record']
    if not body.lstrip().startswith(rec['heading']):
        return None
    criteria, attempts, findings, section, ai = [], [], {}, None, None
    for raw in body.splitlines()[1:]:
        line = raw.strip()
        if line.startswith('Criteria:'):
            criteria = re.findall(r'AR-\d+', line)
            section = None
        elif line.startswith('AI analysis:'):
            ai = line.split(':', 1)[1].strip()
            section = None
        elif line.startswith('Attempted:'):
            section = 'attempted'
        elif line.startswith('Findings:'):
            section = 'findings'
        elif line.startswith('- ') and section == 'attempted':
            m = re.match(r'- (AR-\d+): (.+): (sound|finding (ARF-\d{4}-\d{3,}))$', line)
            attempts.append({'criterion': m.group(1), 'what': m.group(2), 'result': m.group(3).split()[0],
                             'finding': m.group(4)} if m else {'invalid': line})
        elif line.startswith('- ') and section == 'findings':
            m = re.match(r'- (ARF-\d{4}-\d{3,}): (\w+), (.+)$', line)
            if m:
                findings[m.group(1)] = {'severity': m.group(2), 'settled': m.group(3)}
    return {'criteria': criteria, 'attempts': attempts, 'findings': findings, 'ai': ai}


def record_errors(rec, matched, cfg):
    errs = []
    missing = sorted(set(matched) - set(rec['criteria']))
    if missing:
        errs.append(f"the review note does not name {', '.join(missing)}")
    for a in rec['attempts']:
        if 'invalid' in a:
            errs.append(f"an attempt is not settled as sound or a finding: {a['invalid']}")
    for cid in matched:
        if not any(a.get('criterion') == cid for a in rec['attempts']):
            errs.append(f'the review note records no attempt against {cid}')
    # AP-2.10.3. A review made entirely of the agent's leads was not performed.
    if rec.get('ai') not in (None, *cfg['record']['ai_analysis']):
        errs.append(f"the AI analysis line must say {' or '.join(cfg['record']['ai_analysis'])}, not {rec['ai']}")
    if rec.get('ai') == 'read':
        for cid in matched:
            if not any(a.get('criterion') == cid and not AI_LEAD.search(a.get('what', '')) for a in rec['attempts']):
                errs.append(f'the review note records no independent attempt against {cid}, only AI leads')
    for a in rec['attempts']:
        if a.get('finding') and a['finding'] not in rec['findings']:
            errs.append(f"finding {a['finding']} is not settled under Findings")
    for fid, f in rec['findings'].items():
        if f['severity'] not in cfg['findings']['severities']:
            errs.append(f"finding {fid} has no severity from {cfg['findings']['severities']}")
        if not (TICKET.search(f['settled']) or 'fixed in this merge request' in f['settled']):
            errs.append(f'finding {fid} is neither fixed in this merge request nor a ticket')
    return errs


def judge(matched, mr, cfg):
    """Errors that hold the merge, for a merge request given as team, author, approvers, and notes."""
    if not matched:
        return []
    designated = {r['gitlab']: r for r in cfg['reviewers']['designated'] if r.get('designated')}
    eligible = [u for u in mr['approvers'] if u in designated and u != mr['author'] and designated[u]['team'] != mr['team']]
    if not eligible:
        return [f"{', '.join(sorted(matched))} need a designated reviewer from outside the {mr['team']} team to approve"]
    errs = []
    for user in eligible:
        notes = [parse_note(n['body'], cfg) for n in mr['notes'] if n['author'] == user]
        notes = [n for n in notes if n]
        if not notes:
            errs.append(f'{user} approved without a review note')
            continue
        errs = record_errors(notes[-1], matched, cfg)
        if not errs:
            return []
    return errs


def diff_changes(base, head):
    """{path: [added lines]} from git."""
    out = subprocess.run(['git', 'diff', '--unified=0', '--no-color', f'{base}...{head}'], capture_output=True, text=True, check=True).stdout
    changes, path = {}, None
    for line in out.splitlines():
        if line.startswith('+++ '):
            path = None if line[4:] == '/dev/null' else line[6:]
            if path:
                changes.setdefault(path, [])
        elif line.startswith('--- a/') and path is None:
            changes.setdefault(line[6:], [])
        elif path and line.startswith('+') and not line.startswith('+++'):
            changes[path].append(line[1:])
    return changes


def main():
    cfg = load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'adversarial-review.yaml'))
    changes = diff_changes(os.environ['CI_MERGE_REQUEST_DIFF_BASE_SHA'], os.environ['CI_COMMIT_SHA'])
    matched = scope(changes, cfg)
    result = {'matched': matched, 'errors': []}
    if matched:
        from pipeline_guard import GitLab
        gl = GitLab(os.environ['CI_API_V4_URL'], os.environ['PIPELINE_GUARD_TOKEN'])
        pid, iid = os.environ['CI_PROJECT_ID'], os.environ['CI_MERGE_REQUEST_IID']
        mr = gl.get(f'/projects/{pid}/merge_requests/{iid}')
        appr = gl.get(f'/projects/{pid}/merge_requests/{iid}/approvals')
        notes = gl.get(f'/projects/{pid}/merge_requests/{iid}/notes', sort='asc')
        # The project's team is its subgroup, such as kestrel/mt1/portal.
        team = os.environ['CI_PROJECT_PATH'].split('/')[1]
        result['errors'] = judge(matched, {
            'team': team, 'author': mr['author']['username'],
            'approvers': [a['user']['username'] for a in appr.get('approved_by', [])],
            'notes': [{'author': n['author']['username'], 'body': n['body']} for n in notes if not n.get('system')]}, cfg)
    json.dump(result, open('adversarial-scope.json', 'w', encoding='utf-8'), indent=2)
    for cid, why in matched.items():
        print(f'{cid}: {why[0]}' + (f' and {len(why) - 1} more' if len(why) > 1 else ''))
    for e in result['errors']:
        print(f'HOLD: {e}')
    sys.exit(1 if result['errors'] else 0)


if __name__ == '__main__':
    main()
