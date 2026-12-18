"""Decide where each CSSP advisory lands. RS-1.7.4, under IRP Section 8.

The Splunk SOAR advisory playbook pulls the CSSP's TAXII 2.1 advisory collection every
pull_minutes, asking only for objects added after its last successful pull, and hands
the bundle and the open incident records to this module. Each STIX 2.1 report is one
advisory. Its object_refs name the indicators, vulnerabilities, and attack patterns it
concerns, and an advisory matches an open incident when any of them appears on the
incident record. A matching advisory becomes an internal comment on every incident it
matches. One that matches none, or is malformed, goes to the CSSP Advisories queue with
its reason, so nothing the CSSP sends is dropped.

  python advisories.py BUNDLE.json INCIDENTS.json   prints the routing as JSON

INCIDENTS.json is a list of open incident records, each with its key and the indicators,
cves, and techniques the record carries.
"""
import json, re, sys

REQUIRED = ('id', 'name', 'published', 'object_refs')  # STIX 2.1 report's required properties


def concerns(report, objects):
    """The indicator values, CVE IDs, and ATT&CK technique IDs a report refers to."""
    found = {'indicators': set(), 'cves': set(), 'techniques': set()}
    for ref in report.get('object_refs') or []:
        o = objects.get(ref)
        if not o:
            continue
        if o.get('type') == 'indicator':
            # A STIX pattern such as [ipv4-addr:value = '203.0.113.7'] holds its values in
            # single quotes.
            found['indicators'] |= set(re.findall(r"'([^']+)'", o.get('pattern', '')))
        elif o.get('type') == 'vulnerability' and re.fullmatch(r'CVE-\d{4}-\d{4,}', o.get('name', '')):
            found['cves'].add(o['name'])
        elif o.get('type') == 'attack-pattern':
            for ext in o.get('external_references') or []:
                if ext.get('source_name') == 'mitre-attack' and ext.get('external_id'):
                    found['techniques'].add(ext['external_id'])
    return found


def route(bundle, incidents):
    """One routing per advisory: the incidents it lands on, or the queue and why."""
    objects = {o.get('id'): o for o in bundle.get('objects') or []}
    out = []
    for r in (o for o in objects.values() if o.get('type') == 'report'):
        missing = [k for k in REQUIRED if not r.get(k)]
        if missing:
            out.append({'advisory': r.get('id'), 'queue': True, 'reason': f"missing {', '.join(missing)}"})
            continue
        c = concerns(r, objects)
        hits = []
        for inc in incidents:
            on = sorted(k for k in c if c[k] & set(inc.get(k) or []))
            if on:
                hits.append({'incident': inc['key'], 'matched_on': on})
        if hits:
            out.append({'advisory': r['id'], 'name': r['name'], 'comment_on': hits})
        else:
            out.append({'advisory': r['id'], 'name': r['name'], 'queue': True, 'reason': 'matches no open incident'})
    return out


if __name__ == '__main__':
    bundle = json.load(open(sys.argv[1], encoding='utf-8'))
    incidents = json.load(open(sys.argv[2], encoding='utf-8'))
    print(json.dumps(route(bundle, incidents), indent=2))
