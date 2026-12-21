"""Decide how a fleet containment action is approved, and write the request. RS-3.3.2,
under IRP Section 5.

The incident lead runs this before any fleet action. It reads the asset's rating from
fleet-containment.yaml for the state given, and prints one of three answers:
  prohibited           The action may not be taken now. It names the runbook procedure
                       whose first steps bring the asset to a state where it may.
  operations-approval  The request to read on the operations line and post to the fleet
                       operations watch, with its approvers and its deadline.
  fleet-operations     Fleet Operations may act at the incident lead's direction.
A device unknown to the OT device register, or a class no asset rates, takes the
default, so an unknown asset always needs approval.

Run from the repository root:
    python infra/response/fleet_approval.py <device-or-asset> <airborne|ground> <incident> [<at, ISO time>]
"""
import datetime, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'fleet-containment.yaml'), encoding='utf-8'))
RUN = {p['id']: p for p in yaml.safe_load(open(os.path.join(HERE, 'fleet-runbook.yaml'), encoding='utf-8'))['procedures']}
OTD = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'ot-devices.yaml'), encoding='utf-8'))


def decide(target, state, incident, at):
    """The rating, and the lines to read or post, for one action on one asset."""
    if state not in ('airborne', 'ground'):
        raise ValueError('state must be airborne or ground')
    cls = next((d['class'] for d in OTD['devices'] if d['id'] == target), None)
    asset = next((a for a in REG['assets'] if a['row'] == target or (cls and cls in a['classes'])), None)
    rating = asset[state] if asset else REG['default']
    name = asset['row'] if asset else f'{target}, whose class is not established'
    lines = [f'Incident {incident}: {name}, with an aircraft under its control {"airborne" if state == "airborne" else "on the ground"}.']
    if rating == 'prohibited':
        p = RUN[asset['procedure']]
        lines.append(f"Prohibited now. Start procedure {p['id']}, whose first step reaches this state: {p['steps'][0]['safe_state']}.")
    elif rating == 'operations-approval':
        r = REG['routing']
        due = at + datetime.timedelta(minutes=r['answer_within_minutes'])
        lines.append(f"Needs approval from {' or '.join(a.lower() if i else a for i, a in enumerate(r['approvers']))}, by {due:%H:%M}Z.")
        lines.append(f"Read it on the operations line, post it to the fleet operations watch, and page the operations lead.")
        if asset and asset.get('limit_hours'):
            lines.append(f"Once approved it lasts {asset['limit_hours']} hours, unless {' and '.join(REG['conduit_cut']['renewed_by'])} renew it.")
        lines.append(f"Without an answer by {due:%H:%M}Z: {r['no_answer']}.")
        if asset:
            lines.append(f"On approval, run procedure {asset['procedure']}.")
    else:
        lines.append(f"Fleet Operations may act at the incident lead's direction, running procedure {asset['procedure']}.")
    return rating, lines


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    at = datetime.datetime.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else datetime.datetime.now(datetime.timezone.utc)
    rating, lines = decide(sys.argv[1], sys.argv[2], sys.argv[3], at)
    print('\n'.join(lines))
    sys.exit({'prohibited': 3, 'operations-approval': 2, 'fleet-operations': 0}[rating])
