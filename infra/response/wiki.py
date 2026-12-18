"""Render the Incident Response Runbooks page from the runbook register. RS-1.1.1 and
RS-1.1.3.

The page stands in for the runbooks space in Confluence. check.py fails when the page
and the register differ, so the steps a responder reads are the ones the check proved.

Run from the repository root: python infra/response/wiki.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Runbooks.md')
PHASES = [('triage', 'Triage'), ('contain', 'Contain'), ('collect', 'Collect evidence'),
          ('eradicate', 'Eradicate'), ('restore', 'Restore')]
RUNS = {'soar-unattended': 'Splunk SOAR, unattended', 'soar-approval': 'Splunk SOAR, after Security Team approval',
        'manual': 'By hand', 'pipeline': 'Protected pipeline job'}

HEAD = """> **Notional system.** KESTREL is fictional. This page stands in for the runbooks space in KESTREL's self-hosted Confluence. It is generated from [`infra/response/runbooks.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/runbooks.yaml) and [`threat-protection.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/threat-protection.yaml) by `infra/response/wiki.py`. Edit those files, not this page.

# KESTREL Incident Response Runbooks

These runbooks are the step layer under the [Incident Response Plan](Incident-Response-Plan) (IRP). The IRP says who decides and how fast, and a runbook says what the responder does. Each runbook names the detection that raises it, the team that executes it, and the IRP version it was last reviewed against. Every step names the group a responder activates to perform it, or the action it invokes from the action table below, which carries the command and who may run it. The runbooks are reviewed with the IRP each year and whenever it is revised.

**Handling.** CUI. These runbooks sit in the IRP's restricted space, with the same circulation list.
"""


def step(s, actions):
    if 'action' in s:
        a = actions.get(s['action'])
        if not a:
            return f"Unknown action `{s['action']}`"
        who = a.get('group') or RUNS.get(a.get('runs'), a.get('runs'))
        if str(a.get('runs')).startswith('soar'):
            who = RUNS.get(a['runs'], a['runs'])
        return f"{a['does']} (`{s['action']}`, {who})"
    return f"{s['do']} ({s['by']})"


def render(reg, tp):
    actions = tp['actions']
    out = [HEAD]
    for cls, title, note in (
            ('cloud', 'Cloud Platform Runbooks', 'Traces to RS-1.1.1. Each uses the cloud provider\'s native response actions, and a Defender for Cloud finding selects it by alert type, as the binding below sets out.'),
            ('ai', 'AI/ML Runbooks', 'Traces to RS-1.1.3. One runbook covers each AI incident type in IRP Section 2. Containment is a model action, such as a rollback, a withdrawal, or suspending an identity, and triage always starts by finding every deployment of the affected version.')):
        out.append(f'\n---\n\n## {title}\n\n*{note}*\n')
        for r in reg['runbooks']:
            if r['class'] != cls:
                continue
            out.append(f"\n### {r['id']}: {r['title']}\n")
            out.append(f"\n**Raised by:** {r['raised_by']}\n")
            out.append(f"\n**Executed by:** {r['team']}. **Reviewed against:** IRP version {r['irp_version']}.\n")
            for key, label in PHASES:
                out.append(f'\n**{label}.**\n\n')
                out.append(''.join(f"{i}. {step(s, actions)}\n" for i, s in enumerate(r['phases'].get(key) or [], 1)))
    b = tp['binding']
    out.append('\n---\n\n## Threat Protection Binding\n\n*Traces to RS-1.1.2.*\n\n')
    out.append(f"{b['provider']} findings reach Splunk through the `{b['source']}` source. A finding that opens or joins an "
               'incident is bound to its Jira Service Management record, which carries the fields below. The incident record '
               'is the master, so the finding follows it and never closes it.\n\n')
    out.append('| Record field | What it carries |\n|---|---|\n')
    out.append(''.join(f'| `{k}` | {v} |\n' for k, v in b['record_fields'].items()))
    out.append('\n| When | The finding |\n|---|---|\n')
    labels = {'on_declared': 'The incident is declared', 'on_closed': 'The incident closes',
              'on_closed_false_positive': 'The incident closes as a false positive',
              'provider_closed_first': 'The provider closes the finding first'}
    out.append(''.join(f'| {labels.get(k, k)} | {v} |\n' for k, v in b['state_sync'].items()))
    out.append('\n| Alert type | Runbook |\n|---|---|\n')
    out.append(''.join(f"| `{p['match']}` | {p['runbook']} |\n" for p in b['runbook_for']))
    out.append('\n---\n\n## Response Actions\n\nA SOAR action runs only under the IRP Section 5 row it names. A manual action '
               'is run by a member of the named group, after activating it for the incident.\n\n')
    out.append('| Action | Does | How | Runs | Under |\n|---|---|---|---|---|\n')
    for aid, a in actions.items():
        under = a.get('irp_row') or a.get('group') or 'The release project'
        out.append(f"| `{aid}` | {a['does']} | {a.get('how', '').replace('|', '/')} | {RUNS.get(a['runs'], a['runs'])} | {under} |\n")
    return ''.join(out)


def main():
    reg = yaml.safe_load(open(os.path.join(HERE, 'runbooks.yaml'), encoding='utf-8'))
    tp = yaml.safe_load(open(os.path.join(HERE, 'threat-protection.yaml'), encoding='utf-8'))
    with open(PAGE, 'w', encoding='utf-8', newline='\n') as f:
        f.write(render(reg, tp))
    print(f'wrote {os.path.relpath(PAGE, ROOT)}')


if __name__ == '__main__':
    main()
