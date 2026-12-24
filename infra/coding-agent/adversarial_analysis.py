"""The adversarial analysis assistant's leads for a high-risk change. AP-2.10.3, under ASP
Section 4.

When infra/pipeline/scripts/adversarial_scope.py matches a merge request to one or more
adversarial review criteria, the assigned reviewer may start the coding agent's
analyze-change task from the merge request. The service reads the complete change set
with the reviewer's own GitLab session, calls analyze() below, and shows the leads to the
reviewer only. The task writes nothing to the repository or the merge request.

Every lead cites a criterion the change matched and a file and line the change touched.
A lead that cites anything else is dropped before the reviewer sees it, and the count of
dropped leads is shown, so the quarterly sample can measure unsupported claims. The
reviewer's record then states whether the analysis was read, and adversarial_scope.py
requires an independent attempt for every matched criterion when it was.
"""
import re

import completion

PROMPT = 'adversarial-analysis.md'
LEAD = re.compile(r'^\s*(AI-\d+)[.:]?\s+(AR-\d+)[,:]?\s+(\S+?):(\d+)[,:]?\s+(.+)$')


def payload(changes, criteria):
    """changes maps each changed path to its added or changed lines, as {line: text}."""
    parts = [f"Criteria matched: {', '.join(criteria)}"]
    for path, lines in sorted(changes.items()):
        parts += [f'File: {path}'] + [f'{n}: {t}' for n, t in sorted(lines.items())]
    return 'BEGIN UNTRUSTED CHANGE DATA\n' + '\n'.join(parts) + '\nEND UNTRUSTED CHANGE DATA'


def leads(answer, changes, criteria):
    """The leads that cite a matched criterion and a changed line, and the count dropped."""
    kept, dropped = [], 0
    for line in answer.splitlines():
        if not line.strip():
            continue
        m = LEAD.match(line)
        if not m or m.group(2) not in criteria or int(m.group(4)) not in changes.get(m.group(3), {}):
            dropped += 1
            continue
        kept.append({'id': m.group(1), 'criterion': m.group(2), 'path': m.group(3), 'line': int(m.group(4)), 'text': m.group(5).strip()})
    return kept, dropped


def analyze(changes, criteria, user, token, transport=completion.post):
    if not criteria:
        raise ValueError('the change matched no adversarial review criterion, so no analysis runs')
    answer = completion.complete(PROMPT, payload(changes, criteria), user, token, transport)
    return leads(answer, changes, criteria)


def note(kept, dropped):
    """The markdown the reviewer sees, marked as input to the review and not the review."""
    out = ['## AI adversarial analysis', '', 'Preparatory input for the reviewer. It is not the review, and no lead is a finding until the reviewer confirms it.', '']
    out += [f"- {k['id']} ({k['criterion']}) {k['path']}:{k['line']}: {k['text']}" for k in kept] or ['- No lead cited a changed line.']
    out += ['', f'{dropped} lead(s) dropped for citing no matched criterion or changed line.']
    return '\n'.join(out)
