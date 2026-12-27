"""Where an activity's evidence folder sits under evidence/.

Evidence is nested by focus area, capability, and outcome, each folder named with its full ID:
evidence/RK/RK-1/RK-1.5/RK-1.5.3/. The nesting comes from the activity ID alone, so no table
maps an ID to its folder. Every tool that builds an evidence path calls this module rather
than joining the parts itself.

    folder('RK-1.5.3')            -> <root>/evidence/RK/RK-1/RK-1.5/RK-1.5.3
    record('RK-1.5.3', 'x.md')    -> <root>/evidence/RK/RK-1/RK-1.5/RK-1.5.3/x.md
    rel('RK-1.5.3')               -> evidence/RK/RK-1/RK-1.5/RK-1.5.3
    readmes()                     -> every activity's README.md, sorted
    current('evidence/RK-1.5.3/x') -> evidence/RK/RK-1/RK-1.5/RK-1.5.3/x, for a delivery's citations
    activity_of(path)             -> the activity ID of the folder a path sits in
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ACTIVITY = re.compile(r'^([A-Z]{2})-(\d+)\.(\d+)\.(\d+)$')
# The glob that matches every activity folder under an evidence directory.
LEVELS = ('*', '*', '*', '*')


def parts(key):
    """The four folder names for an activity: focus area, capability, outcome, activity."""
    m = ACTIVITY.match(key)
    if not m:
        raise ValueError(f'{key!r} is not an activity ID')
    fa, cap, out = m[1], f'{m[1]}-{m[2]}', f'{m[1]}-{m[2]}.{m[3]}'
    return fa, cap, out, key


def rel(key, name=None):
    """The repository-relative path, with forward slashes, of an activity folder or a file in it."""
    p = 'evidence/' + '/'.join(parts(key))
    return f'{p}/{name}' if name else p


def folder(key, evidence=None):
    """The activity's folder, under the repository's evidence/ or the evidence directory given."""
    return os.path.join(evidence or os.path.join(ROOT, 'evidence'), *parts(key))


def record(key, name, evidence=None):
    return os.path.join(folder(key, evidence), name)


def pattern(*tail, evidence=None):
    """A glob over every activity folder, e.g. pattern('README.md') or pattern('*.cklb')."""
    return os.path.join(evidence or os.path.join(ROOT, 'evidence'), *LEVELS, *tail)


def outcome_pattern(outcome, *tail, evidence=None):
    """A glob over one outcome's activity folders, e.g. outcome_pattern('RS-1.3', '*.md')."""
    fa, rest = outcome.split('-', 1)
    cap = f'{fa}-{rest.split(".")[0]}'
    return os.path.join(evidence or os.path.join(ROOT, 'evidence'), fa, cap, outcome, f'{outcome}.*', *tail)


def readmes(evidence=None):
    return sorted(glob.glob(pattern('README.md', evidence=evidence)))


# Filed deliveries are never edited, so they keep the flat paths they cited before the nesting
# (evidence/RK-1.5.3/..., or a glob such as evidence/AI-*). current() reads one in today's layout.
FLAT = re.compile(r'^evidence/([A-Z]{2}-\d+\.\d+\.\d+)(?=/|$)')
FLAT_GLOB = re.compile(r'^evidence/([A-Z]{2})-([^/]*\*[^/]*)(?=/|$)')


def current(path):
    """A repository path as a delivery cited it, translated to the nested layout."""
    m = FLAT.match(path)
    if m:
        return rel(m[1]) + path[m.end():]
    m = FLAT_GLOB.match(path)
    if m:
        return f'evidence/{m[1]}/*/*/{m[1]}-{m[2]}' + path[m.end():]
    return path


def activity_of(path):
    """The activity ID of the folder holding a file, read from the folder's own name."""
    return os.path.basename(os.path.dirname(path))
