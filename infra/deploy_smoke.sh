#!/usr/bin/env bash
# Run inside AWS CloudShell (region ap-south-1) from the repo root.
# Creates: 1 S3 bucket, 1 Lambda function, 1 IAM role. Free-plan credits only.
set -euo pipefail
export AWS_DEFAULT_REGION=ap-south-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET="pipeline-journal-${ACCOUNT_ID}"
FUNCTION="pipeline-smoke"
ROLE="pipeline-smoke-role"
echo "Account: ${ACCOUNT_ID}  Bucket: ${BUCKET}"

aws s3api create-bucket --bucket "$BUCKET" --region ap-south-1 \
  --create-bucket-configuration LocationConstraint=ap-south-1 2>/dev/null || echo "bucket exists"
aws s3api put-public-access-block --bucket "$BUCKET" \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

cat > /tmp/trust.json <<'JSON'
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}
JSON
aws iam create-role --role-name "$ROLE" --assume-role-policy-document file:///tmp/trust.json 2>/dev/null || echo "role exists"
aws iam attach-role-policy --role-name "$ROLE" \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
cat > /tmp/s3policy.json <<JSON
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["s3:GetObject","s3:PutObject"],"Resource":"arn:aws:s3:::${BUCKET}/*"}]}
JSON
aws iam put-role-policy --role-name "$ROLE" --policy-name pipeline-s3 --policy-document file:///tmp/s3policy.json
ROLE_ARN=$(aws iam get-role --role-name "$ROLE" --query Role.Arn --output text)
sleep 10

cd src && zip -q /tmp/function.zip pipeline.py lambda_handler.py && cd ..
aws lambda create-function --function-name "$FUNCTION" --runtime python3.12 \
  --role "$ROLE_ARN" --handler lambda_handler.handler --timeout 120 --memory-size 512 \
  --environment "Variables={OUTPUT_PREFIX=processed/}" \
  --zip-file fileb:///tmp/function.zip 2>/dev/null || \
aws lambda update-function-code --function-name "$FUNCTION" --zip-file fileb:///tmp/function.zip

aws lambda add-permission --function-name "$FUNCTION" --statement-id s3invoke \
  --action lambda:InvokeFunction --principal s3.amazonaws.com \
  --source-arn "arn:aws:s3:::${BUCKET}" 2>/dev/null || echo "permission exists"
FUNCTION_ARN=$(aws lambda get-function --function-name "$FUNCTION" --query Configuration.FunctionArn --output text)
cat > /tmp/notification.json <<JSON
{"LambdaFunctionConfigurations":[{"LambdaFunctionArn":"${FUNCTION_ARN}","Events":["s3:ObjectCreated:*"],"Filter":{"Key":{"FilterRules":[{"Name":"prefix","Value":"raw/"},{"Name":"suffix","Value":".csv"}]}}}]}
JSON
aws s3api put-bucket-notification-configuration --bucket "$BUCKET" \
  --notification-configuration file:///tmp/notification.json

python3 src/generate_data.py /tmp/sample.csv --rows 100000
aws s3 cp /tmp/sample.csv "s3://${BUCKET}/raw/sample.csv"
echo "Uploaded. Wait ~30 seconds, then run:"
echo "aws s3 ls s3://${BUCKET}/processed/ && aws s3 cp s3://${BUCKET}/processed/sample.csv.stats.json -"
