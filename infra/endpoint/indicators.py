"""Render KESTREL's indicator register into the Defender for Endpoint import body.
DI-5.4.4 and DI-5.4.5.

The indicator job runs this after each merge to indicators.yaml and posts the result to
the register's api address, the GCC High and DoD host Microsoft documents. Every
indicator raises an alert as well as acting, so Splunk sees each hit. Attribute rules and
YARA rules are not indicators in Defender for Endpoint, so they are left out here.
NOTIONAL: the import body's field names are confirmed against the live API.

Run: python infra/endpoint/indicators.py [register] > import.json
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def body(reg):
    out = []
    for kind in ('file', 'network'):
        for i in reg.get(kind) or []:
            out.append({'indicatorValue': i['value'], 'indicatorType': i['type'], 'action': i['action'],
                        'title': f"{i['id']}: {i['title']}", 'description': f"{i['title']}. Source: {i['source']}. Approved by the {i['approved_by']}.",
                        'expirationTime': f"{i['expires']}T23:59:59Z", 'severity': i['severity'], 'generateAlert': True})
    return {'Indicators': out}


if __name__ == '__main__':
    reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'indicators.yaml'), encoding='utf-8'))
    print(json.dumps(body(reg), indent=2))
