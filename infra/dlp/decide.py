"""Decide the DLP rules for one item on one path. DA-1.5.3, under the DMP's Appendix and
infra/dlp/rules.yaml.

Each path's enforcing component calls decide() with the path, the item's labels, its
text where the path carries text, and the context the rules need, such as the
requesting nation on the partner API and the identity that sent it. The decision is the strictest action of every
rule the item breaks: block over warn over monitor, and allow when it breaks none. A
pattern rule on a path's documentation prefixes is skipped for a file under them.
Every decision is written as one JSON line for Splunk (the data-security source), with
the rule IDs and never the item's content.

Usage (from the repository root):
    python infra/dlp/decide.py <path> <labels.json> [<file>] [--nation ISO3] [--name NAME] [--actor ID]
It prints the decision and exits 0 when allowed, 2 on warn, 1 on block, and 0 on monitor.
"""
import argparse, datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RULES = yaml.safe_load(open(os.path.join(HERE, 'rules.yaml'), encoding='utf-8'))
LABELS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'catalog', 'labels.yaml'), encoding='utf-8'))
REQUIRED = [k for k, v in LABELS['keys'].items() if v.get('required')]
WORDS = yaml.safe_load(open(os.path.join(ROOT, RULES['words']), encoding='utf-8'))['words']
MARKINGS = [re.compile(m) for m in RULES['markings']]
WORD_RX = re.compile(r'\b(' + '|'.join(re.escape(w) for w in WORDS) + r')\b', re.I) if WORDS else None
ORDER = {'allow': 0, 'monitor': 1, 'warn': 2, 'block': 3}


def releasable_to(labels, nation):
    """True when the record's releasability names the nation, as REL TO USA, GBR does."""
    d = str(labels.get('kestrel-dissemination', ''))
    if not d.startswith('REL TO') or not nation:
        return False
    return nation.upper() in [n.strip().upper() for n in d[len('REL TO'):].split(',')]


def breaks(rule, labels, text, name, context):
    """Whether the item breaks one rule, judged by its kind."""
    c = rule.get('condition') or {}
    if rule['kind'] == 'label':
        if c.get('labels_required') and [k for k in REQUIRED if not labels.get(k)]:
            return True
        if 'rows' in c and str(labels.get('kestrel-info-type')) not in c['rows']:
            return True
        if c.get('releasable_to_requester') and not releasable_to(labels, context.get('nation')):
            return True
        return False
    if rule['kind'] == 'pattern':
        if text is None:
            return False
        if name and any(name.replace('\\', '/').startswith(p) for p in RULES.get('documentation_paths') or []):
            return False
        if c.get('markings') and any(m.search(text) for m in MARKINGS):
            return True
        if c.get('words') and WORD_RX and WORD_RX.search(text):
            return True
    return False  # Configuration rules are enforced by their product, not per item.


def decide(path, labels, text=None, name=None, context=None):
    if path not in RULES['paths']:
        raise ValueError(f'{path} is not a named path, so nothing may leave by it')
    context = context or {}
    hit = [r for r in RULES['rules'] if r['path'] == path and breaks(r, labels or {}, text, name, context)]
    action = max((r['action'] for r in hit), key=ORDER.get, default='allow')
    return {'time': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'path': path, 'item': name, 'action': action, 'rules': [r['id'] for r in hit],
            'info_type': (labels or {}).get('kestrel-info-type'), 'owner': (labels or {}).get('kestrel-owner'),
            'nation': context.get('nation'), 'actor': context.get('actor')}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('labels')
    ap.add_argument('file', nargs='?')
    ap.add_argument('--nation')
    ap.add_argument('--name')
    ap.add_argument('--actor')
    a = ap.parse_args()
    text = open(a.file, encoding='utf-8', errors='replace').read() if a.file else None
    d = decide(a.path, json.load(open(a.labels, encoding='utf-8')), text, a.name or a.file, {'nation': a.nation, 'actor': a.actor})
    print(json.dumps(d, sort_keys=True))
    sys.exit({'block': 1, 'warn': 2}.get(d['action'], 0))
