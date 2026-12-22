"""Turn the inventory's Assets export into the rows security operations read. DI-1.4.2.

Jira Service Management Assets returns each object with its attributes as a list. This
flattens each into one row with the eight required tags and its status, in the form
reconcile.py and refresh.py already read, and from those rows writes:
  inventory   the rows themselves, which the configuration drift job reads (DI-4.3 to DI-4.6)
              and the orphaned resource job reads (DI-2.3.2)
  es          Splunk Enterprise Security's asset lookup, so every finding on an asset
              carries its owning team, segment, environment, exposure, and mission
              criticality, which is how the CSSP's analysts see that context

The hourly inventory sync runs it after it reconciles discovery with Assets, and uploads
the es output as the kestrel_assets asset source in Enterprise Security's Asset and
Identity Management.

Usage: python infra/inventory/assets_export.py EXPORT.json OUT [--es]
"""
import csv, io, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED = yaml.safe_load(open(os.path.join(HERE, 'assets-schema.yaml'), encoding='utf-8'))['required_attributes']
# NOTIONAL: the identifying attributes' names in the KESTREL object schema, confirmed on
# the live Assets instance.
IDENT = {'Name': 'name', 'Resource ID': 'id', 'Type': 'type', 'Subscription': 'subscription', 'IP Address': 'ip',
         'Segment ID': 'segment_id', 'Asset Type': 'asset_type', 'Class': 'class', 'Status': 'status'}
# Enterprise Security's priority from the asset's mission criticality. An asset with no
# rating takes mission-essential's priority, the default the severity model and the
# incident enrichment use, so an untracked asset is never scored lowest. RS-2.4.2.
PRIORITY = {'mission-critical': 'critical', 'mission-essential': 'high', 'mission-support': 'medium', 'administrative': 'low'}
UNRATED = 'mission-essential'
ES_FIELDS = ['ip', 'mac', 'nt_host', 'dns', 'owner', 'priority', 'lat', 'long', 'city', 'country', 'bunit', 'category',
             'pci_domain', 'is_expected', 'should_timesync', 'should_update', 'requires_av']


def flatten(export):
    """One row per object, with the required tags under their own names, retired ones included."""
    rows = []
    for o in export.get('objectEntries', []):
        attrs = {a['objectTypeAttribute']['name']: (a.get('objectAttributeValues') or [{}])[0].get('value', '')
                 for a in o.get('attributes', [])}
        row = {IDENT[k]: v for k, v in attrs.items() if k in IDENT and v}
        row.update({t: attrs.get(t, '') for t in REQUIRED})
        row.setdefault('name', o.get('label', ''))
        row.setdefault('status', 'in service')
        rows.append(row)
    return rows


def es_lookup(rows):
    """Enterprise Security's asset lookup, one line per asset, as CSV text."""
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=ES_FIELDS, lineterminator='\n')
    w.writeheader()
    for r in (x for x in rows if x['status'] != 'retired'):
        r = {k.replace('-', '_'): v for k, v in r.items()}
        name = r.get('name', '')
        host = '.' in name and not r.get('id')
        w.writerow({'ip': r.get('ip', ''), 'nt_host': name.split('.')[0], 'dns': name if host else '',
                    'owner': r.get('owner_team', ''), 'priority': PRIORITY.get(r.get('mission_criticality') or UNRATED, PRIORITY[UNRATED]),
                    'bunit': r.get('owner_team', ''),
                    'category': '|'.join(x for x in (r.get('segment', ''), r.get('environment', ''), f"exposure-{r['exposure']}" if r.get('exposure') else '',
                                                     r.get('mission_criticality') or 'unrated', r.get('asset_type', '')) if x),
                    'is_expected': 'true' if (r.get('mission_criticality') or UNRATED) in ('mission-critical', 'mission-essential') else 'false',
                    'should_update': 'true', 'requires_av': 'true' if host else 'false'})
    return out.getvalue()


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    rows = flatten(json.load(open(argv[0], encoding='utf-8')))
    if '--es' in argv:
        open(argv[1], 'w', encoding='utf-8', newline='').write(es_lookup(rows))
    else:
        json.dump(rows, open(argv[1], 'w', encoding='utf-8'), indent=1)
    print(f'{len(rows)} assets written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
