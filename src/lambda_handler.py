"""Lambda adapter: S3 event -> pipeline core -> quarantine + stats in S3.

Smoke-test version: the load target is SQLite in /tmp (ephemeral).
The experiment version swaps this for RDS MySQL; validation,
quarantine and idempotency logic stay identical.
"""
import json, os, urllib.parse
from dataclasses import asdict
from pipeline import run_pipeline

def handler(event, context):
    import boto3
    s3 = boto3.client("s3")
    results = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        local_in = "/tmp/" + os.path.basename(key)
        s3.download_file(bucket, key, local_in)
        # Fresh DB per invocation: warm containers reuse /tmp, which made
        # repeat runs hit idempotent duplicates instead of a clean load
        # (found in Lambda block 1, 28 Dec 2026). Idempotency across
        # invocations needs a persistent store (RDS); local tests cover it.
        for stale in ("/tmp/pipeline.db", "/tmp/quarantine.csv"):
            if os.path.exists(stale):
                os.remove(stale)
        stats = run_pipeline(local_in, "/tmp/pipeline.db", "/tmp/quarantine.csv")
        out_prefix = os.environ.get("OUTPUT_PREFIX", "processed/")
        s3.upload_file("/tmp/quarantine.csv", bucket,
                       out_prefix + os.path.basename(key) + ".quarantine.csv")
        s3.put_object(Bucket=bucket,
                      Key=out_prefix + os.path.basename(key) + ".stats.json",
                      Body=json.dumps(asdict(stats), indent=2).encode())
        results.append(asdict(stats))
    return {"statusCode": 200, "body": json.dumps(results)}
