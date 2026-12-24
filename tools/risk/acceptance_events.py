"""The risk acceptance log's audit trail. AI-6.4.2, under AISP Section 7.

Every change to the risk acceptance register becomes one or more audit events: created,
granted, refused, reviewed, extended, modified, expired, closed, and reopened. An extension is
its own event, so an acceptance extended eleven times never looks like one granted for a
year. The events go two places:
  - Splunk, as kestrel:app records of the risk-acceptance class, written through the
    shared logging library by the risk-acceptance-events job on every merge that changes
    the register (infra/pipeline/templates/findings.gitlab-ci.yml).
  - The ledger, acceptance-events.yaml beside the register. The merge request that
    changes the register runs sync, so the ledger change is reviewed with it.
check replays the ledger and fails when it does not reproduce the register's live state,
so a change that bypassed the trail shows. It runs in validation and again in the job. The ledger's first events were backfilled from
the register's own dates when the trail began, and say so.

Usage, from the repository root:
  acceptance_events.py check                 replay the ledger against the register
  acceptance_events.py sync [DATE]           append events for every change the ledger lacks
  acceptance_events.py emit OLD.yaml [DATE]  send the events between an old register and
                                             the current one to Splunk
DATE defaults to the demo clock. emit reads SPLUNK_HEC_URL and SPLUNK_HEC_TOKEN_FILE.
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LEDGER = os.path.join(HERE, 'acceptance-events.yaml')
REGISTER = os.path.join(HERE, 'acceptances.yaml')
# The fields whose change is a modification worth its own event. Status, reviews, and
# extensions have events of their own.
WATCHED = ('risk', 'owner', 'blocks', 'ccsd_rows', 'likelihood', 'impact', 'rating', 'compensating', 'ends_when',
           'granted_by', 'decided', 'expires', 'source', 'ai_gate', 'reopened')
STATUS_ACTION = {'granted': 'granted', 'refused': 'refused', 'closed': 'closed', 'expired': 'expired', 'requested': 'reopened'}


def text(v):
    return '' if v is None else str(v)


def clock():
    return json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']


def entries(reg):
    return {e['id']: e for e in (reg or {}).get('acceptances') or [] if e.get('id')}


def ev(acc, action, on, by, detail, source='trail'):
    return {'acceptance': acc, 'action': action, 'date': text(on), 'by': text(by), 'detail': detail, 'source': source}


def changes(old, new, on, source='trail'):
    """The events that turn one entry's state (or None) into another's."""
    out = []
    acc = new['id']
    if old is None:
        out.append(ev(acc, 'created', new.get('requested') or on, new.get('owner'), f"requested from {new['source'].get('kind')} {new['source'].get('ref')}", source))
        old = {'status': 'requested', 'reviews': [], 'extensions': []}
    else:
        diff = sorted(k for k in WATCHED if json.dumps(old.get(k), sort_keys=True, default=str) != json.dumps(new.get(k), sort_keys=True, default=str))
        if diff:
            out.append(ev(acc, 'modified', on, new.get('scored_by'), 'changed ' + ', '.join(diff), source))
    decided_now = new.get('status') in ('granted', 'refused') or (new.get('status') in ('closed', 'expired') and old.get('status') == 'requested' and new.get('decided'))
    if new.get('status') != old.get('status') and decided_now:
        verb = new['status'] if new['status'] in ('granted', 'refused') else 'granted'
        out.append(ev(acc, verb, new.get('decided') or on, new.get('granted_by'), f"rated {new.get('rating')}, expires {text(new.get('expires'))}", source))
    for r in (new.get('reviews') or [])[len(old.get('reviews') or []):]:
        out.append(ev(acc, 'reviewed', r.get('date'), r.get('by'), r.get('decision'), source))
    for x in (new.get('extensions') or [])[len(old.get('extensions') or []):]:
        out.append(ev(acc, 'extended', x.get('date'), x.get('by'), f"to {text(x.get('expires'))}", source))
    if new.get('status') != old.get('status') and new.get('status') in ('closed', 'expired') or (old.get('status') not in (None, 'requested') and new.get('status') == 'requested'):
        when = on
        if source == 'backfill':
            closing = [r for r in new.get('reviews') or [] if r.get('decision') == 'close']
            when = closing[-1]['date'] if closing else on
        out.append(ev(acc, STATUS_ACTION[new['status']], when, new.get('granted_by'), text(new.get('reopened')) or new['status'], source))
    return out


def replay(events):
    """Each acceptance's state as the ledger tells it."""
    st = {}
    for e in events:
        s = st.setdefault(e['acceptance'], {'status': None, 'reviews': 0, 'extensions': 0, 'expires': None})
        a = e['action']
        if a == 'created':
            s['status'] = 'requested'
        elif a in ('granted', 'refused', 'closed', 'expired'):
            s['status'] = a
            if a == 'granted':
                s['expires'] = e['detail'].rsplit('expires ', 1)[-1]
        elif a == 'reopened':
            s['status'] = 'requested'
        elif a == 'reviewed':
            s['reviews'] += 1
        elif a == 'extended':
            s['extensions'] += 1
            s['expires'] = e['detail'][3:]
    return st


def live(entry):
    ext = entry.get('extensions') or []
    return {'status': entry.get('status'), 'reviews': len(entry.get('reviews') or []), 'extensions': len(ext),
            'expires': text(ext[-1].get('expires') if ext else entry.get('expires')) if entry.get('status') != 'requested' else None}


def same_date(a, b):
    # A date the coordinator has yet to fill reads DATE-PENDING on one side only.
    return a == b or 'DATE-PENDING' in (a, b) or None in (a, b)


def problems(reg, events):
    out = []
    st = replay(events)
    have = entries(reg)
    for acc in sorted(set(have) - set(st)):
        out.append(f'{acc}: is in the register but has no event in the ledger')
    for acc in sorted(set(st) - set(have)):
        out.append(f'{acc}: has events but is not in the register, and an entry is never deleted')
    for acc in sorted(set(have) & set(st)):
        want, got = live(have[acc]), st[acc]
        for k in ('status', 'reviews', 'extensions'):
            if want[k] != got[k]:
                out.append(f'{acc}: the register shows {k} {want[k]}, but the ledger replays {got[k]}')
        if want['status'] in ('granted', 'closed', 'expired') and not same_date(want['expires'], got['expires']):
            out.append(f"{acc}: the register expires {want['expires']}, but the ledger replays {got['expires']}")
    for e in events:
        if e.get('action') not in ('created', 'granted', 'refused', 'reviewed', 'extended', 'modified', 'expired', 'closed', 'reopened'):
            out.append(f"{e.get('acceptance')}: unknown event {e.get('action')}")
        if e.get('source') not in ('trail', 'backfill'):
            out.append(f"{e.get('acceptance')}: an event names no source")
    return out


def pending(reg, events, on):
    """Events for every change the ledger lacks, from its replayed state to the register's."""
    st = replay(events)
    out = []
    for acc, e in entries(reg).items():
        s = st.get(acc)
        if s is None:
            out += changes(None, e, on)
            continue
        old = {'status': s['status'], 'reviews': (e.get('reviews') or [])[:s['reviews']], 'extensions': (e.get('extensions') or [])[:s['extensions']]}
        out += [x for x in changes(old, e, on) if x['action'] != 'modified']
    return out


def record(e, release, env):
    """The kestrel:app record for one event, under the schema's risk-acceptance class."""
    return dict(cls='risk-acceptance', action=e['action'], result='success', user=e['by'] or 'unknown', src='risk-acceptance-register',
                object=e['acceptance'], initiator=e['by'] or 'unknown', reason=e['detail'])


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8')) or {}


def write_ledger(doc):
    head = open(LEDGER, encoding='utf-8').read().split('\nevents:')[0]
    with open(LEDGER, 'w', encoding='utf-8', newline='\n') as f:
        f.write(head + '\nevents:\n')
        for e in doc['events']:
            f.write('  - ' + json.dumps(e, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    reg, doc = load(REGISTER), load(LEDGER)
    doc.setdefault('events', [])
    if a[:1] == ['check']:
        errs = problems(reg, doc['events'])
        if errs:
            sys.exit('\n'.join(errs) + '\nRun acceptance_events.py sync after a reviewed change to the register.')
        print(f"Acceptance ledger: {len(doc['events'])} events replay to the register's {len(entries(reg))} entries")
    elif a[:1] == ['sync']:
        new = pending(reg, doc['events'], a[1] if len(a) > 1 else clock())
        doc['events'] += new
        write_ledger(doc)
        print(f'appended {len(new)} events')
    elif a[:1] == ['emit'] and len(a) >= 2:
        sys.path.insert(0, os.path.join(ROOT, 'infra', 'logging'))
        import kestrel_log  # noqa: E402
        on = a[2] if len(a) > 2 else dt.date.today().isoformat()
        old = entries(load(a[1]))
        new = [x for acc, e in entries(reg).items() for x in changes(old.get(acc), e, on)]
        log = kestrel_log.Logger('risk-acceptance-log', release=os.environ.get('CI_COMMIT_SHORT_SHA', 'local'), env='prod',
                                 sink=kestrel_log.HecSink(os.environ['SPLUNK_HEC_URL'], os.environ['SPLUNK_HEC_TOKEN_FILE']))
        tid = kestrel_log.new_trace_id()
        for x in new:
            r = record(x, None, None)
            log.emit(r.pop('cls'), r.pop('action'), r.pop('result'), trace_id=tid, **r)
        print(f'sent {len(new)} events')
    else:
        sys.exit(__doc__)
