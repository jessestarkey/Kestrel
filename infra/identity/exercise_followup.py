"""Decide the follow-up training a social engineering round calls for. GV-2.3.2, under
Section 4 of the training procedures and infra/identity/training.yaml.

After each round, the Security Team passes the round's results and the previous round's.
Each result names the person's DoD ID number, team, program, and result. The decisions:
  refresher   each person who failed takes the refresher, due due_days after the round
  repeat      each person who also failed the previous round goes to their team lead and
              the ISSM, who decide what more the person needs
  briefing    each team whose failure rate passes the threshold, with at least min_team
              people tested, gets a briefing from the Security Team
  invalid     a result naming an unknown program, or a result its program cannot record
The decisions become Training Completion requests and tasks in the service desk, so the
refresher is tracked like any other course.

Usage: python exercise_followup.py input.json   (prints the decisions as JSON)
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EX = yaml.safe_load(open(os.path.join(HERE, 'training.yaml'), encoding='utf-8'))['exercises']
PROGRAMS = {p['id']: p for p in EX['programs']}


def decide(data):
    day = dt.date.fromisoformat(data['round_date'])
    fu = EX['follow_up']
    out = {k: [] for k in ('refresher', 'repeat', 'briefing', 'invalid')}
    failed_before = {str(r['dod_id']) for r in data.get('previous', []) if r['result'] in EX['failures']}
    teams = {}
    for r in data['results']:
        prog = PROGRAMS.get(r.get('program'))
        if not prog or r.get('result') not in EX['results'][prog['kind']]:
            out['invalid'].append(r)
            continue
        failed = r['result'] in EX['failures']
        t = teams.setdefault(r['team'], [0, 0])
        t[0] += 1
        t[1] += failed
        if failed:
            due = (day + dt.timedelta(days=fu['refresher']['due_days'])).isoformat()
            out['refresher'].append({'dod_id': r['dod_id'], 'course': fu['refresher']['id'], 'due': due})
            if str(r['dod_id']) in failed_before:
                out['repeat'].append({'dod_id': r['dod_id'], 'team': r['team'], 'to': 'team lead and ISSM'})
    for team, (tested, failed) in sorted(teams.items()):
        if tested >= fu['min_team'] and failed * 100 > fu['team_failure_percent'] * tested:
            out['briefing'].append({'team': team, 'tested': tested, 'failed': failed,
                                    'due': (day + dt.timedelta(days=fu['briefing_days'])).isoformat()})
    return out


if __name__ == '__main__':
    print(json.dumps(decide(json.load(open(sys.argv[1], encoding='utf-8'))), indent=1))
