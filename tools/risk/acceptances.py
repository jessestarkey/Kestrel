"""Read KESTREL's risk acceptance register. RK-1.4.

The register is acceptances.yaml beside this file. check_acceptances.py holds it to the
Risk Acceptance Process, and wiki.py writes its table. Another check that relies on an
acceptance, such as a hardening waiver register, imports this module and calls in_force()
with the acceptance ID it cites, so a waiver can never outlive the decision behind it.
"""
import datetime as dt
import os
import re

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'acceptances.yaml'), encoding='utf-8'))


def bands(charter_text):
    """Section 1's rating bands, as (low, high, rating), read from the charter."""
    sec1 = re.search(r'^## 1\. .*?(?=^## )', charter_text, re.M | re.S).group(0)
    return [(int(a), int(b), r) for a, b, r in re.findall(r'^\| (\d+) to (\d+) \| ([A-Za-z ]+) \|$', sec1, re.M)]


def rating(likelihood, impact, band_list):
    score = likelihood * impact
    return next((r for a, b, r in band_list if a <= score <= b), None)


def expires_on(entry):
    """The date an acceptance ends: its last extension's expiry, or its own."""
    ext = entry.get('extensions') or []
    return day(ext[-1]['expires']) if ext else day(entry['expires'])


def in_force(acc_id, on, path=None):
    """The acceptance with this ID if it is granted and unexpired on the given date, else None."""
    for e in load(path).get('acceptances') or []:
        if e.get('id') == acc_id:
            if e.get('status') == 'granted' and day(e['decided']) <= day(on) <= expires_on(e):
                return e
            return None
    return None
