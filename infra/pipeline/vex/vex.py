"""Write a release image's CycloneDX VEX document. AP-2.11.3, under ASP Section 3.

Reads the image's enriched SBOM record (sbom_enrichment.py) and the determinations in
statements.yaml, and writes one CycloneDX 1.6 document listing every vulnerability the
enrichment matched to a component of that image:

  - a vulnerability with a determination for this digest carries its state, its
    justification or response, and its detail
  - one with none is published as in_triage, so a consumer never reads silence as
    not affected

A determination for another digest is never applied, since each release is decided on
its own. The pipeline attaches the document to the image as a signed attestation and
uploads it to Dependency-Track, so the next correlation shows the decision instead of
asking for it again.

Usage: vex.py --enrichment sbom-enrichment.json --out vex.cdx.json [--statements FILE] [--timestamp ISO]
"""
import argparse, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def build(enrichment, statements, timestamp):
    digest = enrichment['digest']
    mine = {(s['vulnerability'], s['component']): s for s in statements if s.get('digest') == digest}
    vulns = []
    for c in enrichment['components']:
        for v in c['vulnerabilities']:
            s = mine.get((v['id'], c['purl']))
            analysis = {'state': 'in_triage', 'detail': 'Matched by the SBOM enrichment, and not yet determined for this release.'}
            if s:
                analysis = {'state': s['state'], 'detail': s['detail'], 'firstIssued': f"{s['decided']}T00:00:00Z",
                            'lastUpdated': f"{s['decided']}T00:00:00Z"}
                if s.get('justification'):
                    analysis['justification'] = s['justification']
                if s.get('response'):
                    analysis['response'] = [s['response']]
            vulns.append({'bom-ref': f"{v['id']}@{c['purl']}", 'id': v['id'], 'source': {'name': v.get('source') or 'UNKNOWN'},
                          'analysis': analysis, 'affects': [{'ref': c['purl']}]})
    return {'bomFormat': 'CycloneDX', 'specVersion': '1.6', 'version': 1,
            'metadata': {'timestamp': timestamp, 'component': {'type': 'container', 'name': enrichment['image'].split('@')[0],
                                                               'bom-ref': digest, 'hashes': [{'alg': 'SHA-256', 'content': digest.split(':', 1)[1]}]}},
            'vulnerabilities': vulns}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--enrichment', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--statements', default=os.path.join(HERE, 'statements.yaml'))
    ap.add_argument('--timestamp', default=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    a = ap.parse_args(argv)
    enrichment = json.load(open(a.enrichment, encoding='utf-8'))
    statements = yaml.safe_load(open(a.statements, encoding='utf-8')).get('statements') or []
    doc = build(enrichment, statements, a.timestamp)
    json.dump(doc, open(a.out, 'w', encoding='utf-8'), indent=1)
    states = {}
    for v in doc['vulnerabilities']:
        states[v['analysis']['state']] = states.get(v['analysis']['state'], 0) + 1
    print(f"{enrichment['digest']}: {len(doc['vulnerabilities'])} vulnerabilities, {states or 'none'}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
