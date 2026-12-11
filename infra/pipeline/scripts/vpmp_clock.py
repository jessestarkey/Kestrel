"""Name the VPMP tags an application's fielded dependencies carry. AP-5.12.1.

VPMP Section 2 places each finding in a remediation tier from four inputs, and moves it
up one tier for a critical or agent-callable application. This script reads the three
the application decides from its intake record, and the release pipeline tags the
application's Dependency-Track project with them. Dependency-Track copies the tags to
each ticket as labels, and the tiering job in infra/vpmp/tier.py reads them there.

  exposure-public    intake records public users, mission partners, or internet-facing
                     endpoints, since the DMZ edge publishes the application
  exposure-internal  otherwise
  criticality-tierN  the criticality tier infra/inventory/tagging.yaml gives the segment
                     the application is hosted in, when intake names one
  agent-callable     AI agents call the application

Usage: python vpmp_clock.py RECORD
RECORD is the application's intake record in infra/jira/records. Prints the tags joined
by commas, and fails if the record is not approved or lacks either answer.
"""
import os, sys
import yaml

PUBLIC = {'Mission partners', 'Public users', 'Internet-facing endpoints'}
TAGGING = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'inventory', 'tagging.yaml')


def clock(record, segment_tiers=None):
    if segment_tiers is None:
        segment_tiers = yaml.safe_load(open(TAGGING, encoding='utf-8'))['segment_tiers']
    if record.get('status') != 'Approved':
        raise ValueError(f"{record.get('record')}: intake is {record.get('status')}, not Approved")
    answers = record.get('answers') or {}
    if 'Users and exposure' not in answers or 'Called by AI agents' not in answers:
        raise ValueError(f"{record.get('record')}: intake does not record exposure and agent calls")
    exposure = {a.replace('[ANSWER REQUIRED]', '').strip() for a in str(answers['Users and exposure']).split(',')}
    agents = str(answers['Called by AI agents']).replace('[ANSWER REQUIRED]', '').strip()
    tags = ['exposure-public' if exposure & PUBLIC else 'exposure-internal']
    host = str((record.get('fields') or {}).get('host', ''))
    segment = next((s for s in sorted(segment_tiers, key=len, reverse=True) if host.startswith(s)), None)
    if segment:
        tags.append(f'criticality-{segment_tiers[segment]}')
    if agents == 'Yes':
        tags.append('agent-callable')
    return ','.join(tags)


if __name__ == '__main__':
    try:
        print(clock(yaml.safe_load(open(sys.argv[1], encoding='utf-8'))))
    except ValueError as e:
        sys.exit(str(e))
