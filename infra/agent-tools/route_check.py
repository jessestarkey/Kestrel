"""The deterministic route check on the mission-planning agent's drafts. AI-8.7.1, under
AISP Section 2, and the condition ID-3.3.9's composition review sets on ACC-2029-001.

The planning tool gateway runs this check on every draft whose kind the contracts'
route_check names, before it asks the tool-call policy and before it signs anything. The
check uses no model. It reads only the route the draft carries and the approved areas the
session's validated get_approved_areas responses returned, so a draft the model shaped
toward a wrong area fails on geometry, whatever the prompt said. A draft passes when:
  (1) its route parses as two or more waypoints of the fixed form, up to the limit,
  (2) every area it cites came from a validated area response in this session,
  (3) it cites at least one operating area, and every cited operating area has a polygon
      that parses,
  (4) each leg of the route lies inside one cited operating area, with both ends inside
      and no edge of that area touched or crossed, and
  (5) no waypoint or leg touches or enters any restricted airspace or no-fly area the
      session received, cited or not. A restrictive area whose polygon does not parse
      fails every draft in the session, so a malformed boundary never reads as clear.
A point on a boundary counts as outside an operating area and inside a restrictive one.

Coordinates are decimal degrees, written "LAT LON" and separated by commas, as in
"34.1250 -116.4100, 34.1300 -116.3900". The geometry is planar in degrees, which holds for
operating areas a few tens of kilometres across. No polygon may span more than 180 degrees
of longitude, so a ring that crosses the antimeridian is refused rather than misread.
"""
import re

POINT = re.compile(r'^\s*(-?[0-9]{1,2}(?:\.[0-9]{1,6})?)\s+(-?[0-9]{1,3}(?:\.[0-9]{1,6})?)\s*$')


def parse(text, minimum):
    """The waypoints or ring of a coordinate string, or None if any part breaks the form."""
    if not isinstance(text, str) or not text.strip():
        return None
    out = []
    for part in text.split(','):
        m = POINT.match(part)
        if not m:
            return None
        lat, lon = float(m.group(1)), float(m.group(2))
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return None
        out.append((lat, lon))
    return out if len(out) >= minimum else None


def ring(text):
    """A polygon's vertices, without a repeated closing vertex, or None."""
    pts = parse(text, 3)
    if pts and pts[0] == pts[-1]:
        pts = pts[:-1]
    if not pts or len(pts) < 3 or max(p[1] for p in pts) - min(p[1] for p in pts) > 180:
        return None
    return pts


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _on_segment(p, a, b):
    return _cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def _touches(a, b, c, d):
    """Whether segment ab meets segment cd anywhere, including at an end."""
    d1, d2, d3, d4 = _cross(c, d, a), _cross(c, d, b), _cross(a, b, c), _cross(a, b, d)
    if d1 * d2 < 0 and d3 * d4 < 0:
        return True
    return _on_segment(a, c, d) or _on_segment(b, c, d) or _on_segment(c, a, b) or _on_segment(d, a, b)


def edges(poly):
    return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]


def on_boundary(p, poly):
    return any(_on_segment(p, a, b) for a, b in edges(poly))


def inside(p, poly):
    """Strictly inside, by ray casting. A point on an edge is not inside."""
    if on_boundary(p, poly):
        return False
    hit = False
    for a, b in edges(poly):
        if (a[1] > p[1]) != (b[1] > p[1]):
            x = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x > p[0]:
                hit = not hit
    return hit


def leg_inside(a, b, poly):
    return inside(a, poly) and inside(b, poly) and not any(_touches(a, b, c, d) for c, d in edges(poly))


def leg_clear(a, b, poly):
    return not (inside(a, poly) or on_boundary(a, poly) or inside(b, poly) or on_boundary(b, poly)
                or any(_touches(a, b, c, d) for c, d in edges(poly)))


def check(params, areas, rules):
    """The reasons a draft's route fails, or an empty list. areas maps each area ID the
    session received to its kind and polygon text."""
    reasons = []
    route = parse(params.get(rules['param']), 2)
    if route is None:
        return [f"the draft's {rules['param']} is not two or more waypoints of the form LAT LON, separated by commas"]
    if len(route) > rules['max_waypoints']:
        return [f"the route has {len(route)} waypoints, more than the {rules['max_waypoints']} the check allows"]
    cited = list(params.get('area_ids') or [])
    unseen = [a for a in cited if a not in areas]
    if unseen:
        reasons.append(f"the draft cites {', '.join(unseen)}, which no approved area response in this session returned")
    operating = {}
    for a in cited:
        kind, text = areas.get(a, (None, None))
        if kind in rules['operating_kinds']:
            poly = ring(text)
            if poly is None:
                reasons.append(f'{a} has no polygon the check can read')
            else:
                operating[a] = poly
    if not any(areas.get(a, (None, None))[0] in rules['operating_kinds'] for a in cited):
        reasons.append('the draft cites no operating area to hold the route')
    restrictive = {}
    for a, (kind, text) in sorted(areas.items()):
        if kind in rules['restrictive_kinds']:
            poly = ring(text)
            if poly is None:
                reasons.append(f'{a} is {kind} with a polygon the check cannot read, so no route in this session can be cleared')
            else:
                restrictive[a] = poly
    legs = list(zip(route, route[1:]))
    for i, (a, b) in enumerate(legs, 1):
        if operating and not any(leg_inside(a, b, poly) for poly in operating.values()):
            reasons.append(f'leg {i} leaves every cited operating area')
        for rid, poly in restrictive.items():
            if not leg_clear(a, b, poly):
                reasons.append(f'leg {i} enters or touches {rid}, {areas[rid][0]}')
    return reasons
