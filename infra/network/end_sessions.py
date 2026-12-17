"""End remote desktop sessions during an incident. NE-2.7.8, under IRP Section 5.

A Platform Cloud Administrator runs this from a privileged access workstation, signed in
with the Azure CLI and holding Contributor on the VDI spoke through PIM, once the ISSO on
call or the ISSM approves. It has two forms:
  --user UPN    logs off every desktop session the account holds, in every host pool.
  --pool NAME   stops the pool's session hosts taking new sessions, then logs off every
                session on them. Undo it with --pool NAME --reopen once the incident allows.
A session is logged off by force rather than disconnected, because a disconnected session
keeps running and its owner can reconnect to it. Without --execute it prints the plan and
changes nothing. Each run writes a JSON record of every call and its result, which goes
in the incident record. It reads the host pools from remote-access.yaml.

Usage: python infra/network/end_sessions.py (--user UPN | --pool NAME [--reopen])
           --incident INC-YYYY-NNNN [--execute] [--record out.json]
"""
import argparse, datetime, json, os, re, subprocess, sys
from urllib.parse import quote
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'remote-access.yaml'), encoding='utf-8'))
ARM = 'https://management.usgovcloudapi.net'
API = 'api-version=2022-09-09'


def subscription():
    """The VDI spoke's subscription, from its tfvars."""
    t = open(os.path.join(ROOT, 'infra', 'landing-zone', 'vdi', 'kestrel.auto.tfvars'), encoding='utf-8').read()
    return re.search(r'^subscription_id\s*=\s*"([^"]+)"', t, re.M).group(1)


def pool_url(pool):
    return (f'{ARM}/subscriptions/{subscription()}/resourceGroups/rg-vdi-pools/providers/'
            f'Microsoft.DesktopVirtualization/hostPools/hp-kestrel-{pool}')


def az(method, url, body=None):
    """Call Azure Resource Manager through the Azure CLI, which holds the operator's token."""
    cmd = ['az', 'rest', '--method', method, '--url', url, '--output', 'json']
    if body is not None:
        cmd += ['--body', json.dumps(body)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or f'az rest {method} failed')
    return json.loads(r.stdout) if r.stdout.strip() else {}


def plan(args, call=az):
    """The calls to make, as (method, url, body, why), reading current sessions with call."""
    steps = []
    pools = [args.pool] if args.pool else sorted(REG['host_pools'])
    for pool in pools:
        base = pool_url(pool)
        if args.pool:
            for h in call('GET', f'{base}/sessionHosts?{API}').get('value', []):
                host = h['name'].split('/')[-1]
                allow = bool(args.reopen)
                steps.append(('PATCH', f'{base}/sessionHosts/{host}?{API}', {'properties': {'allowNewSession': allow}},
                              f'{"reopen" if allow else "drain"} {host}'))
            if args.reopen:
                continue
        query = '&$filter=' + quote(f"userPrincipalName eq '{args.user}'") if args.user else ''
        for s in call('GET', f'{base}/userSessions?{API}{query}').get('value', []):
            _, host, sid = s['name'].split('/')
            upn = s.get('properties', {}).get('userPrincipalName', '')
            if args.user and upn.lower() != args.user.lower():
                continue
            steps.append(('DELETE', f'{base}/sessionHosts/{host}/userSessions/{sid}?{API}&force=true', None,
                          f'log off {upn} on {host}'))
    return steps


def main(argv=None, call=az):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    who = p.add_mutually_exclusive_group(required=True)
    who.add_argument('--user')
    who.add_argument('--pool', choices=sorted(REG['host_pools']))
    p.add_argument('--reopen', action='store_true')
    p.add_argument('--incident', required=True)
    p.add_argument('--execute', action='store_true')
    p.add_argument('--record')
    args = p.parse_args(argv)
    if not re.fullmatch(REG['disconnect']['record_id'], args.incident):
        p.error(f'--incident must be an incident record ID like INC-2028-0042, not {args.incident}')
    if args.reopen and not args.pool:
        p.error('--reopen applies only to --pool')
    if args.user and not re.fullmatch(r'[^@\s]+@[^@\s]+', args.user):
        p.error('--user must be a user principal name')
    record = {'incident': args.incident, 'started': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
              'target': args.user or f'pool {args.pool}', 'executed': args.execute, 'steps': []}
    failed = 0
    for method, url, body, why in plan(args, call):
        result = 'planned'
        if args.execute:
            try:
                call(method, url, body)
                result = 'done'
            except RuntimeError as e:
                result, failed = f'failed: {e}', failed + 1
        record['steps'].append({'action': why, 'method': method, 'url': url, 'result': result})
        print(f'{result}: {why}')
    if not record['steps']:
        print('no sessions or hosts to act on')
    record['finished'] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    if args.record:
        json.dump(record, open(args.record, 'w', encoding='utf-8'), indent=2)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
