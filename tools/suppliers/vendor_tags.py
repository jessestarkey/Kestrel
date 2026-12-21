"""Name the VPMP tags a vendor product's Dependency-Track project carries. AP-2.12.2.

A product with an application record takes the tags its intake record gives, through the
same vpmp_clock.py KESTREL's own releases use, so a vendor finding is tiered exactly as a
first-party one. A product still awaiting its record has no intake answers to read, so it
takes exposure-internal and the highest criticality weight, mission-critical, until its
record is opened. The tiering job then never ranks an unrecorded product too low.

Usage: python vendor_tags.py PRODUCT
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import vpmp_clock

UNRECORDED = 'exposure-internal,mission-critical'


def tags(product):
    inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))['applications']
    rec = inv.get(product)
    if not rec or rec.get('origin') != 'third-party':
        return UNRECORDED
    intake = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'jira', 'records', rec['intake']), encoding='utf-8'))
    return vpmp_clock.clock(intake, source=rec['intake'])


if __name__ == '__main__':
    print(tags(sys.argv[1]))
