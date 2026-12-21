"""List the reports an incident record owes, and when each is due. RS-1.6.1 and RS-1.6.2,
under IRP Section 3.

The incident lead runs this when an incident is declared and again whenever its severity
or scope changes. Each due time is measured from the record's discovered time, never from
declaration or containment, since a program that measures from containment reports late.
A report due after another, such as a partner notice after the AO's, is measured from the
earlier report's deadline.

The record's flags: severity, discovered (ISO 8601), cjcsm_reportable, partner_data,
personal_information, performer_laptop, and vendor_product.

Run: python infra/response/reporting.py record.json [reporting.yaml]
It prints one line per report owed, as JSON.
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TRIGGERS = {
    'every-declared': lambda r: True,
    'cjcsm-reportable': lambda r: bool(r.get('cjcsm_reportable')),
    'severity-1-2': lambda r: r.get('severity') in (1, 2),
    'severity-3-4': lambda r: r.get('severity') in (3, 4),
    'partner-data': lambda r: bool(r.get('partner_data')),
    'personal-information': lambda r: bool(r.get('personal_information')),
    'performer-laptop': lambda r: bool(r.get('performer_laptop')),
    'vendor-product': lambda r: bool(r.get('vendor_product')),
}


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'reporting.yaml'), encoding='utf-8'))


def due(record, cfg):
    """Every obligation the record triggers, with its deadline from discovery where it has one."""
    found = dt.datetime.fromisoformat(str(record['discovered']).replace('Z', '+00:00'))
    out, by_name = [], {}
    for o in cfg['obligations']:
        check = TRIGGERS.get(o['trigger'])
        if check is None:
            raise ValueError(f"{o['obligation']}: unknown trigger {o['trigger']!r}")
        if not check(record):
            continue
        hours = o.get('deadline_hours')
        if isinstance(hours, dict):
            hours = hours.get(record.get('severity'))
        when = None
        if hours is not None:
            base = by_name.get(o.get('after'), found) if o.get('after') else found
            when = base + dt.timedelta(hours=hours)
            by_name.setdefault(o['obligation'], when)
        out.append({'obligation': o['obligation'], 'due': when.isoformat() if when else o['deadline_text'],
                    'reports': o['reports'], 'approves': o['approves'], 'channel': o['channel'],
                    'to': o.get('deadline_to', o['obligation'])})
    return out


if __name__ == '__main__':
    args = sys.argv[1:] + [None]
    if not args[0]:
        sys.exit(__doc__)
    for line in due(json.load(open(args[0], encoding='utf-8')), load(args[1])):
        print(json.dumps(line))
