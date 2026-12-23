"""Vet inbound indicators and hand the admitted ones to detection. RK-2.3.2 and RK-2.3.3.

The Splunk SOAR indicator playbook pulls the CSSP's TAXII 2.1 indicator collection each
hour and passes the new STIX 2.1 bundle to this module, which applies the vetting rules in
threat-intel.yaml to every indicator. Each one is admitted, held for the analyst, or
rejected, with its reasons:
  - rejected when its producer is not a register source, it has expired or gone stale, it
    names an observable KESTREL does not collect, or its confidence is missing or below
    the floor
  - down-confidenced when nothing ties it to an intelligence requirement, since appearing
    on a list is no claim of its own
  - admitted when the confidence left reaches admit_at, and otherwise held in the vetting
    queue for the analyst
An admitted indicator leaves with the confidence vetting set and a valid_until, taken from
the producer or from its observable's lifetime. handoff() builds the STIX 2.1 bundle for
Indicator of Compromise (IOC) Feed Management, and carried() refuses a bundle in which any
indicator lacks its source, confidence, or expiry.

release() applies the outbound rules to a bundle KESTREL proposes to contribute to the
CSSP (RK-2.3.1). An indicator leaves only when KESTREL produced it, the ISSM's recorded
determination releases it, it carries an allowed TLP marking, a confidence, and an expiry,
it was not derived from a source whose terms forbid resharing, and its pattern names no
address or domain of KESTREL's own estate.

  python indicators.py BUNDLE.json [OUT.json]   prints the decisions, and writes the hand-off
"""
import datetime, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load_register(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'threat-intel.yaml'), encoding='utf-8'))


def clock():
    return datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def day(ts):
    """The date part of a STIX timestamp, or None."""
    return datetime.date.fromisoformat(ts[:10]) if isinstance(ts, str) and re.match(r'\d{4}-\d{2}-\d{2}', ts) else None


def observables(pattern):
    """The STIX cyber-observable object types a pattern compares, such as ipv4-addr."""
    return set(re.findall(r"([a-z0-9-]+):[a-z_]", re.sub(r"'[^']*'", "''", pattern or '')))


def has_context(ind, ctx):
    chains = {p.get('kill_chain_name') for p in ind.get('kill_chain_phases') or []}
    return bool(chains & set(ctx['kill_chains']) or set(ind.get('labels') or []) & set(ctx['labels']))


def vet(bundle, reg, today):
    """One decision per indicator in the bundle: admit, analyst, or reject, with reasons."""
    v = reg['vetting']
    out = []
    for ind in (o for o in bundle.get('objects') or [] if o.get('type') == 'indicator'):
        reasons = []
        source = v['producers'].get(ind.get('created_by_ref'))
        if not source:
            reasons.append('its producer is not a source in the threat intelligence register')
        types = observables(ind.get('pattern'))
        unseen = sorted(t for t in types if t not in v['observables'])
        if ind.get('pattern_type', 'stix') != 'stix' or not types:
            reasons.append('it has no STIX pattern KESTREL can match')
        elif unseen:
            reasons.append(f"KESTREL collects no {', '.join(unseen)} it could match")
        until = day(ind.get('valid_until'))
        made = day(ind.get('modified') or ind.get('created'))
        if ind.get('revoked'):
            reasons.append('its producer revoked it')
        if until and until <= today:
            reasons.append('it has expired')
        elif not until and (not made or (today - made).days > v['max_age_days']):
            reasons.append(f"it is older than {v['max_age_days']} days with no expiry")
        conf = ind.get('confidence')
        if not isinstance(conf, int) or conf < v['confidence']['floor']:
            reasons.append(f"its confidence is missing or below {v['confidence']['floor']}")
        if reasons:
            out.append({'id': ind.get('id'), 'decision': 'reject', 'source': source, 'reasons': reasons})
            continue
        notes = []
        if not has_context(ind, v['context']):
            conf -= v['confidence']['list_only']
            notes.append(f"nothing ties it to a requirement, so its confidence drops by {v['confidence']['list_only']}")
        if not until:
            # An indicator with no expiry takes the shortest lifetime among its observables.
            days = min(v['observables'][t]['expiry_days'] for t in types)
            until = today + datetime.timedelta(days=days)
            notes.append(f'it had no expiry, so it expires in {days} days')
        decision = 'admit' if conf >= v['confidence']['admit_at'] else 'analyst'
        if decision == 'analyst':
            notes.append(f"its confidence of {conf} is below {v['confidence']['admit_at']}, so the analyst decides")
        out.append({'id': ind['id'], 'decision': decision, 'source': source, 'confidence': conf,
                    'valid_until': until.isoformat() + 'T00:00:00.000Z', 'reasons': notes})
    return out


def handoff(bundle, decisions, now):
    """The STIX 2.1 bundle of admitted indicators, each carrying source, confidence, and expiry."""
    objs = {o.get('id'): o for o in bundle.get('objects') or []}
    keep, producers = [], set()
    for d in decisions:
        if d['decision'] != 'admit':
            continue
        ind = dict(objs[d['id']])
        ind.update({'confidence': d['confidence'], 'valid_until': d['valid_until'], 'modified': now,
                    'x_kestrel_source': d['source']})
        keep.append(ind)
        producers.add(ind['created_by_ref'])
    ids = [objs[p] for p in sorted(producers) if p in objs]
    return {'type': 'bundle', 'id': bundle.get('id', 'bundle--vetted'), 'objects': ids + keep}


def carried(out, reg):
    """Problems with a hand-off bundle: any indicator missing a field the register says it carries."""
    want = {'source': 'x_kestrel_source', 'confidence': 'confidence', 'valid_until': 'valid_until'}
    problems = []
    for ind in (o for o in out.get('objects') or [] if o.get('type') == 'indicator'):
        for f in reg['handoff']['carries']:
            if ind.get(want[f]) in (None, ''):
                problems.append(f"{ind.get('id')}: carries no {f}")
    return problems


def own_estate(pattern, never):
    """The addresses and domains in a STIX pattern that belong to KESTREL's own estate."""
    found = []
    nets = [ipaddress.ip_network(n) for n in never['networks']]
    for v in re.findall(r"'([^']*)'", pattern or ''):
        try:
            addr = ipaddress.ip_network(v, strict=False)
            if any(addr.subnet_of(n) for n in nets if n.version == addr.version):
                found.append(v)
            continue
        except ValueError:
            pass
        host = re.sub(r'^[a-z]+://', '', v.lower()).split('/')[0]
        if any(host == d or host.endswith('.' + d) for d in never['domains']):
            found.append(v)
    return found


def release(bundle, determinations, reg):
    """One decision per indicator KESTREL proposes to share: release or withhold, with reasons."""
    o = reg['sharing']['outbound']
    allowed = set(o['markings'].values())
    dets = {d.get('id'): d for d in determinations}
    out = []
    for ind in (x for x in bundle.get('objects') or [] if x.get('type') == 'indicator'):
        reasons = []
        if ind.get('created_by_ref') != o['identity']:
            reasons.append('KESTREL did not produce it, so it is not KESTREL\'s to share')
        d = dets.get(ind.get('x_kestrel_determination'))
        if not d or d.get('by') != o['determination_by'] or d.get('decision') != 'release':
            reasons.append(f"no release determination by the {o['determination_by']} is recorded for it")
        elif d.get('pso_required') and not d.get('pso'):
            reasons.append('its determination needs the PSO, who has not joined it')
        if not set(ind.get('object_marking_refs') or []) & allowed:
            reasons.append('it carries no TLP marking the ISSM may release')
        if not isinstance(ind.get('confidence'), int) or not ind.get('valid_until'):
            reasons.append('it carries no confidence or no expiry')
        derived = set(ind.get('x_kestrel_derived_from') or []) & set(o['never_reshared'])
        if derived:
            reasons.append(f"it was derived from {', '.join(sorted(derived))}, whose terms forbid resharing")
        own = own_estate(ind.get('pattern'), o['never_names'])
        if own:
            reasons.append(f"its pattern names KESTREL's own estate: {', '.join(own)}")
        out.append({'id': ind.get('id'), 'decision': 'withhold' if reasons else 'release', 'reasons': reasons})
    return out


if __name__ == '__main__':
    reg = load_register()
    bundle = json.load(open(sys.argv[1], encoding='utf-8'))
    today = clock()
    decisions = vet(bundle, reg, today)
    print(json.dumps(decisions, indent=2))
    if len(sys.argv) > 2:
        out = handoff(bundle, decisions, today.isoformat() + 'T00:00:00.000Z')
        problems = carried(out, reg)
        if problems:
            sys.exit('\n'.join(problems))
        json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), indent=1)
