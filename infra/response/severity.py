"""Compute an incident's severity from its inputs. RS-2.5.1 and RS-2.5.2, under IRP Section 2.

The Splunk SOAR declare step calls score() as a custom function, with the inputs that
enrichment put on the record. Each input sets a floor from severity.yaml, the most severe
floor wins, and an unconfirmed detection is scored one level lower. The result carries
every floor, so the record shows how the severity was reached.

An input value the model does not know is refused rather than guessed, since a wrong
default would page the wrong people. The one exception is a missing mission criticality,
which is treated as mission-essential, as automation.yaml's enrichment records it.

Run: python infra/response/severity.py record.json [severity.yaml]
It prints the result as JSON.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'severity.yaml'), encoding='utf-8'))


def score(record, model):
    """Return the severity, the floor each input set, and whether confidence lowered it."""
    inp = model['inputs']
    floors = {}
    event = record.get('event')
    if event == 'compromise':
        crit = record.get('mission_criticality') or 'mission-essential'
        if crit not in inp['event']['compromise']:
            raise ValueError(f'unknown mission criticality {crit!r}')
        floors['event'] = inp['event']['compromise'][crit]
    elif event in inp['event']:
        floors['event'] = inp['event'][event]
    else:
        raise ValueError(f'unknown event {event!r}')
    for name in ('data', 'scope', 'aircraft'):
        value = record.get(name, 'none' if name != 'scope' else 'one-asset')
        if value not in inp[name]:
            raise ValueError(f'unknown {name} {value!r}')
        floors[name] = inp[name][value]
    ai = record.get('ai_type')
    if ai:
        t = next((x for x in model['ai_types'] if x['type'] == ai), None)
        if t is None:
            raise ValueError(f'unknown AI incident type {ai!r}')
        floors['ai_type'] = min([t['severity']] + [v for k, v in (t.get('raised_if') or {}).items() if record.get(k)])
    confidence = record.get('confidence', 'unconfirmed')
    # DE-1.5.3. A deception trigger has no benign explanation, so it is never discounted.
    if event in (model.get('confirmed_events') or []):
        confidence = 'confirmed'
    if confidence not in model['confidence']:
        raise ValueError(f'unknown confidence {confidence!r}')
    computed = min(floors.values())
    severity = min(max(model['tiers']), computed + model['confidence'][confidence])
    return {'severity': severity, 'computed_before_confidence': computed, 'floors': floors, 'confidence': confidence}


def override(result, new, by_role, reason, model):
    """Apply a responder's change. Any responder may raise a severity. Only the incident
    lead may lower one, and every change needs its reason."""
    if not reason:
        raise ValueError('a severity override needs its reason on the record')
    if new == result['severity']:
        return dict(result)
    if new > result['severity']:
        allowed = model['override']['lower']
        if by_role != allowed:
            raise PermissionError(f'only {allowed.lower()} may lower a severity')
    return dict(result, severity=new, overridden_by=by_role, reason=reason)


if __name__ == '__main__':
    args = sys.argv[1:] + [None]
    if not args[0]:
        sys.exit(__doc__)
    print(json.dumps(score(json.load(open(args[0], encoding='utf-8')), load(args[1])), indent=2))
