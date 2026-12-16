"""Read KESTREL's application security requirements. AP-1.3.

check.py holds requirements.yaml to ASP Section 2, and wiki.py writes its tables into the
ASP. Both share these helpers, so the digest the baseline records is computed one way.
"""
import hashlib
import json
import os

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILE = os.path.join(HERE, 'requirements.yaml')


def load(path=None):
    return yaml.safe_load(open(path or FILE, encoding='utf-8'))


def digest(reqs):
    """The SHA-256 of the requirement set, independent of key order and file layout."""
    return hashlib.sha256(json.dumps(reqs, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()


def approved(data):
    """The digest of the latest approved requirement set: the last change, or the baseline."""
    changes = data.get('changes') or []
    return (changes[-1] if changes else data.get('baseline') or {}).get('digest')


def active(data):
    return [r for r in data.get('requirements') or [] if r.get('status', 'active') == 'active']
