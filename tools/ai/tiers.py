"""The AI/ML Governance Charter's Section 1 tier criteria. GV-4.1.2.

The use case inventory's check derives each recorded tier from these criteria, and the
application intake's AI section proposes a tier from the requesting team's answers with
the same function. Model size and sophistication play no part.

criteria keys:
  affects_flight  its output can affect a flight, an aircraft, or a release to partners
  acts            none, proposes (a person approves each action), or autonomous
  output          mission, code, or support (internal support with no mission effect)
  reviewed        a person reviews mission output before it is used
  data            any of personal, partner, vendor
  reach           any of internal, partners, agents
"""


def tier(c):
    if c['affects_flight'] or c['acts'] == 'autonomous' or (c['output'] == 'mission' and not c['reviewed']):
        return 'High'
    if c['output'] in ('mission', 'code') or c['acts'] == 'proposes' or c['data'] or set(c['reach']) - {'internal'}:
        return 'Moderate'
    return 'Low'
