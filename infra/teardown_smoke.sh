#!/usr/bin/env bash
# Deletes everything deploy_smoke.sh created. Run after exporting logs.
set -euo pipefail
export AWS_DEFAULT_REGION=ap-south-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET="pipeline-journal-${ACCOUNT_ID}"
aws s3 rm "s3://${BUCKET}" --recursive || true
aws s3api delete-bucket --bucket "$BUCKET" || true
aws lambda delete-function --function-name pipeline-smoke || true
aws iam delete-role-policy --role-name pipeline-smoke-role --policy-name pipeline-s3 || true
aws iam detach-role-policy --role-name pipeline-smoke-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole || true
aws iam delete-role --role-name pipeline-smoke-role || true
echo "Teardown done. Check Billing for credits used."
