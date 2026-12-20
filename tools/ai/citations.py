"""Mark each claim in an AI assistant's summary as cited or unverified. GV-4.7.2.

The alert triage service runs this on every summary before the Splunk SOAR playbook
attaches it to a finding, under the AI/ML Governance Charter's Section 7. A claim is one
line of the summary that begins with "- ". It is cited when it names, in square brackets,
the identifier of at least one event attached to the finding, as in [evt:4f1c]. A claim
with no citation, or citing an event the finding does not carry, is marked unverified,
however plausible it reads. The summary always opens with the decision rule, so the
analyst never reads the assistant's output as a decision.

Run: python tools/ai/citations.py SUMMARY_FILE EVENT_ID [EVENT_ID ...]
It prints the marked summary, and exits 1 when any claim is unverified, so the playbook
can flag the finding for the analyst.
"""
import re, sys

BANNER = 'AI summary. It informs the analyst on duty, who makes every decision on this finding.'
CITE = re.compile(r'\[((?:evt:[\w-]+)(?:\s*,\s*evt:[\w-]+)*)\]')


def mark(summary, events):
    """The marked summary, and the number of unverified claims."""
    events = set(events)
    out, unverified = [BANNER], 0
    for line in summary.splitlines():
        if not line.startswith('- '):
            if line.strip():
                out.append(line)
            continue
        cited = {c.strip()[4:] for m in CITE.finditer(line) for c in m.group(1).split(',')}
        if cited and cited <= events:
            out.append(line)
        else:
            unverified += 1
            out.append(f'- UNVERIFIED: {line[2:]}')
    return '\n'.join(out), unverified


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    text, bad = mark(open(sys.argv[1], encoding='utf-8').read(), sys.argv[2:])
    print(text)
    sys.exit(1 if bad else 0)
