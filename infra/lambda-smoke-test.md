# Lambda + S3 smoke test (first real AWS run)

Region: ap-south-1 (Mumbai). Free plan credits only.

1. Create S3 bucket: pipeline-journal-<unique-suffix>, block public access.
2. Create Lambda function: pipeline-smoke, Python 3.12, 512 MB, timeout 2 min.
   Upload a zip containing src/pipeline.py and src/lambda_handler.py.
   Handler: lambda_handler.handler. Environment: OUTPUT_PREFIX=processed/
3. Give the Lambda role S3 read/write on this bucket only.
4. Add S3 trigger: bucket, prefix raw/, suffix .csv, ObjectCreated events.
5. Upload a 100,000-row synthetic CSV to raw/. Check processed/ for the
   quarantine CSV and stats JSON. Compare counts with the local run.
6. Re-upload the same file: stats must show the idempotent behaviour
   planned for the RDS version (smoke version uses ephemeral SQLite,
   so this checks trigger and quarantine, not durable idempotency).
7. Teardown: delete trigger, function, bucket contents and bucket.
   Check Billing credits used.
