"""Find DNS records whose target is gone. NE-3.5.3.

The hourly inventory sync exports every record in KESTREL's zones and every address and
name a live resource answers on, then runs this. A record is dangling when:
  (1) an address record points at an address no live resource holds, or
  (2) an alias points at a provider-hosted name, such as one under usgovcloudapi.net,
      that no live resource answers on, since anyone who creates a resource with that
      name then answers for KESTREL's.
An alias to another name in KESTREL's own zones is followed, so a chain ending at a
dangling record is reported once, at each record in the chain. A finding goes to the
owning team through Resource Decommissioning Governance (DI-2.3), which retires the
record or records why it stays. A record held for a planned resource is listed in
the register's held entries with its ticket and date, and is skipped until then.

Inputs, as JSON:
  records   [{zone, name, type, target, source}] from the Grid's WAPI and Azure DNS
  live      {addresses: [...], names: [...]} from dns-targets.kql and the Grid's IPAM
  held      [{name, ticket, until}] records kept for a resource still being built

Run: python infra/network/dangling_dns.py <records.json> <live.json> [held.json] [as-of]
"""
import datetime, json, sys

PROVIDER_SUFFIXES = ('usgovcloudapi.net', 'azure.us', 'usgovtrafficmanager.net', 'azurewebsites.us',
                     'cloudapp.usgovcloudapi.net', 'azurefd.us', 'azure-api.us')


def dangling(records, live, held=(), as_of=None):
    """Return one finding per dangling record, in record order."""
    addrs, names = set(live.get('addresses', [])), {n.lower().rstrip('.') for n in live.get('names', [])}
    as_of = as_of or datetime.date.today()
    skip = {h['name'].lower() for h in held if datetime.date.fromisoformat(str(h['until'])) >= as_of}
    by_name = {}
    for r in records:
        by_name.setdefault(r['name'].lower().rstrip('.'), []).append(r)

    def broken(r, seen):
        t = r['target'].lower().rstrip('.')
        if r['type'] in ('A', 'AAAA'):
            return None if t in addrs else f"points at {t}, which no live resource holds"
        if r['type'] != 'CNAME':
            return None
        if t in by_name and t not in seen:
            reasons = [broken(x, seen | {t}) for x in by_name[t]]
            bad = [x for x in reasons if x]
            return f"aliases {t}, which {bad[0]}" if bad and len(bad) == len(reasons) else None
        if t.endswith(PROVIDER_SUFFIXES) and t not in names:
            return f"aliases {t}, a provider name no live resource answers on, so anyone may claim it"
        return None

    out = []
    for r in records:
        n = r['name'].lower().rstrip('.')
        if n in skip:
            continue
        why = broken(r, {n})
        if why:
            out.append({'name': r['name'], 'zone': r['zone'], 'type': r['type'], 'target': r['target'],
                        'source': r.get('source', ''), 'reason': why, 'route': 'DI-2.3'})
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    held = json.load(open(a[2], encoding='utf-8')) if len(a) > 2 else []
    as_of = datetime.date.fromisoformat(a[3]) if len(a) > 3 else None
    found = dangling(json.load(open(a[0], encoding='utf-8')), json.load(open(a[1], encoding='utf-8')), held, as_of)
    print(json.dumps(found, indent=1))
    sys.exit(1 if found else 0)
