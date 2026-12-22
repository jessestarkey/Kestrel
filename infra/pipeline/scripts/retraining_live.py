"""Assemble the fielded retraining pipeline's live state for the integrity check. AI-9.3.1.

Reads the workspace schedule (az ml schedule show), each datastore resolved to its account
and container, and the resource group's activity log, and prints the live state in the
shape of the version of record, definitions/retraining-record.json:

  schedule       name, trigger type and expression, the pipeline job it creates, enabled
  datastores     each binding the record names, as the account and container it reaches
  feature_store  the lakeFS repository, from the job's kestrel.feature_store tag
  compute        the job's default compute
  identity       the job's identity type and the user-assigned identity it names
  promotion      the registry path a candidate is pushed to, from kestrel.promotion_target
  tags           the schedule's tags, where kestrel.request cites a change
  changes        who last wrote the schedule or a datastore, and through which client

The activity log names the client by its application ID in the token's claims. Which ID
is the studio, the CLI, or the SDK is confirmed on the live tenant [CONFIRM].

  python retraining_live.py SCHEDULE.json DATASTORES.json ACTIVITY.json RECORD.json
"""
import json, sys

FIELDS = {
    'MICROSOFT.MACHINELEARNINGSERVICES/WORKSPACES/SCHEDULES/WRITE': 'schedule',
    'MICROSOFT.MACHINELEARNINGSERVICES/WORKSPACES/DATASTORES/WRITE': 'datastores',
}


def build(schedule, datastores, activity, record):
    job = schedule.get('create_job') or {}
    if isinstance(job, str):
        job = {'id': job}
    tags = job.get('tags') or {}
    identity = job.get('identity') or {}
    uai = identity.get('user_assigned_identities') or []
    live = {
        'schedule': {
            'name': schedule.get('name'),
            'trigger': {'type': (schedule.get('trigger') or {}).get('type'),
                        'expression': (schedule.get('trigger') or {}).get('expression')},
            'create_job': job.get('id') or job.get('name'),
            'enabled': schedule.get('is_enabled'),
        },
        'datastores': {k: datastores.get(k) for k in sorted(set(record.get('datastores', {})) | set(datastores))},
        'feature_store': tags.get('kestrel.feature_store'),
        'compute': (job.get('settings') or {}).get('default_compute') or job.get('compute'),
        'identity': {'type': identity.get('type'),
                     'user_assigned': (uai[0].get('resource_id') if uai and isinstance(uai[0], dict) else (uai[0] if uai else None))},
        'promotion': tags.get('kestrel.promotion_target'),
        'tags': schedule.get('tags') or {},
        'changes': [],
    }
    for e in sorted(activity, key=lambda e: e.get('eventTimestamp', '')):
        op = str((e.get('operationName') or {}).get('value', '')).upper()
        if op in FIELDS and str((e.get('status') or {}).get('value', '')).lower() == 'succeeded':
            live['changes'] = [c for c in live['changes'] if c['field'] != FIELDS[op]]
            live['changes'].append({'field': FIELDS[op], 'caller': e.get('caller', 'unknown'),
                                    'interface': (e.get('claims') or {}).get('appid', 'unknown'),
                                    'at': e.get('eventTimestamp')})
    return live


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    s, d, a, r = (json.load(open(p, encoding='utf-8')) for p in sys.argv[1:5])
    print(json.dumps(build(s, d or {}, a, r), indent=1))
