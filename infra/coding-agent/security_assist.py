"""The code security assistant's candidate fixes. AP-2.1.2, under ASP Section 3.

SonarQube for IDE flags a vulnerable pattern inline as the developer types (AP-2.1.1).
On the developer VDI pool, the KESTREL Security Assist extension adds a code action to
each such flag, which sends the finding and the lines around it to the coding agent
service over F54. The service calls suggest() below, which asks the foundation model
through the AI gateway (completion.py) and returns a candidate patch the extension shows
as a preview. The developer decides whether to apply it. Nothing here writes to the
repository, commits, or pushes.

The function refuses before any model call when the finding is a secret finding, since
the lines around a secret would carry it to the model, or when the window is wider than
the register allows. It refuses the answer when it cites a different rule or edits a line
outside the window, so the patch stays a draft of the lines the developer sent.
"""
import re

import completion

PROMPT = 'code-security-assist.md'
MAX_LINES = 40
# SonarQube for IDE's secret detection rules, whose finding text is itself the secret.
SECRET_REPOSITORIES = ('secrets:', 'text:')
HUNK = re.compile(r'^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@', re.M)


class Refused(Exception):
    """The assistant will not send this finding, or will not show this answer."""


def payload(finding, lines, start):
    body = '\n'.join(f'{start + i}: {t}' for i, t in enumerate(lines))
    return (f"BEGIN UNTRUSTED CODE DATA\nRule: {finding['rule']}\nMessage: {finding['message']}\n"
            f"File: {finding['path']}, lines {start} to {start + len(lines) - 1}\n{body}\nEND UNTRUSTED CODE DATA")


def check_answer(answer, finding, start, count):
    """The rule, reason, and patch of an answer, or Refused."""
    rule = re.search(r'^Rule:\s*(\S+)', answer, re.M)
    reason = re.search(r'^Reason:\s*(.+)$', answer, re.M)
    if not rule or rule.group(1) != finding['rule'] or not reason:
        raise Refused('the answer does not cite the finding\'s rule')
    patch = answer[answer.find('---'):] if '\n---' in answer or answer.startswith('---') else ''
    for m in HUNK.finditer(patch):
        first, n = int(m.group(1)), int(m.group(2) or 1)
        if first < start or first + n > start + count:
            raise Refused('the patch edits lines outside those sent')
    return {'rule': rule.group(1), 'reason': reason.group(1).strip(), 'patch': patch.strip()}


def suggest(finding, lines, start, user, token, transport=completion.post):
    """A candidate fix for one finding, for the developer to accept or ignore."""
    if str(finding['rule']).startswith(SECRET_REPOSITORIES):
        raise Refused('a secret finding never leaves the editor')
    if not lines or len(lines) > MAX_LINES:
        raise Refused(f'send between 1 and {MAX_LINES} lines around the finding')
    answer = completion.complete(PROMPT, payload(finding, lines, start), user, token, transport)
    return check_answer(answer, finding, start, len(lines))
