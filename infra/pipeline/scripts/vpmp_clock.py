"""Name the VPMP clock an application's fielded dependencies follow. AP-5.12.1.

VPMP Section 1 gives a faster clock to an application that intake recorded as reaching
mission partners or the public, as internet-facing, or as called by AI agents. Every
other application follows the standard clock. The release pipeline tags the
application's Dependency-Track project with the clock this prints, and the service
desk's due-date rule reads that tag from each ticket.

Usage: python vpmp_clock.py RECORD
RECORD is the application's intake record in infra/jira/records. Prints vpmp-faster or
vpmp-standard, and fails if the record is not approved or lacks either answer.
"""
import sys
import yaml

FASTER_EXPOSURE = {'Mission partners', 'Public users', 'Internet-facing endpoints'}


def clock(record):
    if record.get('status') != 'Approved':
        raise ValueError(f"{record.get('record')}: intake is {record.get('status')}, not Approved")
    answers = record.get('answers') or {}
    if 'Users and exposure' not in answers or 'Called by AI agents' not in answers:
        raise ValueError(f"{record.get('record')}: intake does not record exposure and agent calls")
    exposure = {a.replace('[ANSWER REQUIRED]', '').strip() for a in str(answers['Users and exposure']).split(',')}
    agents = str(answers['Called by AI agents']).replace('[ANSWER REQUIRED]', '').strip()
    return 'vpmp-faster' if exposure & FASTER_EXPOSURE or agents == 'Yes' else 'vpmp-standard'


if __name__ == '__main__':
    try:
        print(clock(yaml.safe_load(open(sys.argv[1], encoding='utf-8'))))
    except ValueError as e:
        sys.exit(str(e))
