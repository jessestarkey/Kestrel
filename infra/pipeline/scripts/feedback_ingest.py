"""Admit or refuse one feedback submission before it reaches the retraining store. AI-7.4.1,
under AISP Section 6 and infra/pipeline/feedback.yaml.

The feedback endpoint calls admit() on every submission, after it has validated the
caller's token or client certificate. A submission is admitted only when all of these
hold:
  (1) It names a registered submitter class, and the endpoint authenticated it the way
      that class requires: a person by a token in one of the class's bundles, a system by
      its registered workload identity and a verified release record, a device by its
      registered tail number and certificate profile.
  (2) Its format is one the class may send, for a model the class may correct.
  (3) It is bound to the inference it corrects, which the inference log holds, for the
      same model version and zone, and for a person the same session.
  (4) The inference was not canary or test traffic.
The result is one feedback record in the application log's format, accepted or rejected
with its reason, so the channel detections see every decision.

Usage, for a manual check of one submission:
  feedback_ingest.py SUBMISSION.json INFERENCE.json
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def register():
    return yaml.safe_load(open(os.path.join(ROOT, 'infra', 'pipeline', 'feedback.yaml'), encoding='utf-8'))


def decide(sub, inference, reg):
    """(admitted, reason) for one submission and the inference record it names."""
    cls = next((s for s in reg['submitters'] if s['id'] == sub.get('source')), None)
    if not cls:
        return False, 'not a registered submitter class'
    auth = sub.get('auth') or {}
    # (1)
    if not auth.get('validated'):
        return False, 'not authenticated, and KESTREL accepts no anonymous feedback'
    if cls['kind'] == 'person' and not set(auth.get('bundles') or []) & set(cls['bundles']):
        return False, 'the person holds no bundle registered to submit'
    if cls['kind'] == 'system' and (auth.get('workload') != cls['identity'] or not sub.get('release_record')):
        return False, 'not the registered workload identity, or no verified release record'
    if cls['kind'] == 'device':
        tails = {c['tail_number'] for c in cls.get('clients') or []}
        if sub.get('tail_number') not in tails or auth.get('certificate_profile') != cls['certificate_profile']:
            return False, 'not a registered aircraft with its device certificate'
    # (2)
    if sub.get('format') not in cls['formats'] or sub.get('model') not in cls['models']:
        return False, 'a format or model this submitter class may not send'
    # (3)
    if cls['kind'] != 'device':
        if not inference or inference.get('inference_id') != sub.get('inference_id'):
            return False, 'names no inference the log holds'
        if inference.get('model') != sub.get('model') or inference.get('model_version') != sub.get('model_version'):
            return False, 'the inference came from another model version'
        if cls['kind'] == 'person' and (inference.get('session_id') != sub.get('session_id') or inference.get('zone') != sub.get('zone')):
            return False, 'the inference was not served to this session in this zone'
        # (4)
        if inference.get('traffic') in reg['excluded_traffic'] or inference.get('user') in reg['excluded_traffic']:
            return False, 'corrects canary or test traffic'
    return True, 'admitted'


def record(sub, admitted, reason, release):
    """The feedback record the shared logging library writes for this decision."""
    return {'class': 'feedback', 'action': 'accepted' if admitted else 'rejected', 'result': 'success' if admitted else 'rejected',
            'app': 'feedback-endpoint', 'release': release, 'user': (sub.get('auth') or {}).get('principal') or 'anonymous',
            'object': sub.get('inference_id') or sub.get('round'), 'session_id': sub.get('session_id'),
            'model': sub.get('model'), 'feedback_source': sub.get('source'), 'reason': reason}


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sub = json.load(open(sys.argv[1], encoding='utf-8'))
    inf = json.load(open(sys.argv[2], encoding='utf-8'))
    ok, why = decide(sub, inf, register())
    print(json.dumps(record(sub, ok, why, 'manual'), indent=2))
    sys.exit(0 if ok else 1)
