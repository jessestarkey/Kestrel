"""Decide each change to the access eligibility and vendor rights attributes. DA-1.2.5.

Two sources drive the subject attributes the decision service reads, as
attribute-feeds.yaml sets out. The PSO sends an event for each suspension, withdrawal,
restoration, or debriefing, and a full extract each day. The Data Team's catalog sends an
event when a payload vendor agreement ends. decide() turns the events and the extract into
directory updates. An event acts at once, since a token already issued outlives an
account disable. A person on the directory but missing from the PSO's extract is treated
as withdrawn, so access never outlives the record. An extract that would withdraw more
than the halt share stops instead, because a truncated extract looks the same.

Run: python infra/access/attribute_sync.py state.json
where state.json holds {"directory": [...], "events": [...], "extract": [...] or null}.
It prints the updates and exits 1 if the run halted.
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
FEEDS = yaml.safe_load(open(os.path.join(HERE, 'attribute-feeds.yaml'), encoding='utf-8'))
EVENT_VALUE = {'suspend': 'suspended', 'withdraw': 'withdrawn', 'debrief': 'withdrawn', 'restore': 'eligible'}


def decide(directory, events, extract=None, feeds=FEEDS):
    """(updates, halted). Each update names the person, attribute, new value, and why."""
    people = {p['dod_id']: {'eligibility': p.get('eligibility'), 'vendor_rights': list(p.get('vendor_rights') or [])} for p in directory}
    hours = feeds['attributes']
    updates = []

    def set_attr(pid, attr, value, why):
        if pid in people and people[pid][attr] != value:
            people[pid][attr] = value
            updates.append({'dod_id': pid, 'attribute': attr, 'value': value, 'why': why,
                            'within_hours': hours[attr]['withdraw_within_hours']})

    for e in sorted(events, key=lambda e: e.get('at', '')):
        pid, kind = e['dod_id'], e['kind']
        if kind in EVENT_VALUE:
            set_attr(pid, 'eligibility', EVENT_VALUE[kind], f"the PSO's {kind} event")
            if kind == 'debrief':
                set_attr(pid, 'vendor_rights', [], 'a debriefing ends every vendor agreement')
        elif kind == 'agreement-end':
            if pid in people:
                set_attr(pid, 'vendor_rights', [v for v in people[pid]['vendor_rights'] if v != e['vendor']],
                         f"the {e['vendor']} agreement ended")
        else:
            raise ValueError(f'unknown event kind {kind!r}')

    if extract is None:
        return updates, False
    record = {r['dod_id']: r['eligibility'] for r in extract}
    planned = []
    for pid, p in people.items():
        want = record.get(pid, 'withdrawn')
        if want != p['eligibility']:
            planned.append((pid, want, 'the PSO extract' if pid in record else "absent from the PSO's extract"))
    withdrawals = sum(1 for pid, want, _ in planned if want != 'eligible' and people[pid]['eligibility'] == 'eligible')
    eligible = sum(1 for p in people.values() if p['eligibility'] == 'eligible')
    if withdrawals > max(feeds['halt_minimum'], feeds['halt_share'] * eligible):
        return updates, True
    for pid, want, why in planned:
        set_attr(pid, 'eligibility', want, why)
    return updates, False


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    state = json.load(open(sys.argv[1], encoding='utf-8'))
    ups, halted = decide(state['directory'], state.get('events', []), state.get('extract'))
    for u in ups:
        print(f"{u['dod_id']} {u['attribute']} -> {u['value']} within {u['within_hours']} hours: {u['why']}")
    if halted:
        sys.exit('the extract would withdraw more than the halt share of eligible people, so it was not applied')
