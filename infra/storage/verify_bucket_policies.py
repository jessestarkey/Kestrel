"""Compare each data lake zone's deployed bucket policy with its rendered file. DI-3.3.3.

verify-bucket-policies.yml runs this after every change to a zone and each day. For each
file in bucket-policies/, it reads the bucket's deployed policy with the AWS CLI against
StorageGRID's S3 endpoint, or from a directory of saved policies with --deployed. Both
are compared as parsed JSON, so key order and spacing do not count. One result line per
bucket is written as JSON, for the universal forwarder to send to Splunk. The script
exits 1 if any bucket has drifted, has no policy, or could not be read.

Run: python infra/storage/verify_bucket_policies.py RESULT_FILE (--endpoint URL | --deployed DIR)
"""
import argparse, datetime as dt, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERED = os.path.join(HERE, 'bucket-policies')


def deployed_policy(bucket, args):
    if args.deployed:
        path = os.path.join(args.deployed, f'{bucket}.json')
        return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else None
    r = subprocess.run(['aws', 's3api', 'get-bucket-policy', '--bucket', bucket, '--endpoint-url', args.endpoint,
                        '--output', 'json'], capture_output=True, text=True)
    if r.returncode:
        return None
    # The CLI returns the policy as a JSON string inside its Policy field.
    return json.loads(json.loads(r.stdout)['Policy'])


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('result_file')
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--endpoint')
    src.add_argument('--deployed')
    args = ap.parse_args(argv)
    results = []
    for name in sorted(os.listdir(RENDERED)):
        bucket = name[:-5]
        want = json.load(open(os.path.join(RENDERED, name), encoding='utf-8'))
        have = deployed_policy(bucket, args)
        state = 'missing' if have is None else ('match' if have == want else 'drift')
        results.append({'time': dt.datetime.now(dt.timezone.utc).isoformat(), 'check': 'bucket-policy',
                        'bucket': bucket, 'state': state})
    os.makedirs(os.path.dirname(os.path.abspath(args.result_file)), exist_ok=True)
    with open(args.result_file, 'a', encoding='utf-8') as f:
        for r in results:
            f.write(json.dumps(r) + '\n')
    bad = [r for r in results if r['state'] != 'match']
    for r in bad:
        print(f"{r['bucket']}: {r['state']}")
    print(f'{len(results) - len(bad)} of {len(results)} bucket policies match their rendered files')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
