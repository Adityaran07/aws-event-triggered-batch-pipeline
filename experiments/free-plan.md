# Free execution plan (zero out-of-pocket)

Decision needed: whose new AWS account, and confirmation neither author has
used an AWS account that makes them ineligible as a new customer.

## Route
1. Local development and tests on this repository (free, already working).
   LocalStack/moto may be used for API-level testing only; emulator timings
   must never appear as AWS results in the manuscript.
2. Real experiments on a new AWS account on the Free plan:
   $100 sign-up credit plus up to $100 from onboarding activities,
   up to 6 months. Lambda also has an always-free monthly allowance
   (1M requests, 400,000 GB-seconds). S3, EC2 and RDS draw from credits.
3. Cost results in the paper are calculated from published AWS pricing for
   the chosen region and date, not from the credit balance.

## Guardrails
- Choose the Free plan, not the Paid plan. Set a budget alarm on day one.
- Region: ap-south-1 (Mumbai) if all needed services are available there.
- No NAT gateway, no provisioned concurrency, no load balancer left running.
- EC2 and RDS run only during experiment blocks, then stop/delete.
  A small RDS instance left on all month is the main credit drain.
- Avoid AWS Glue DPU-heavy runs; Spark comparison runs locally or on a
  free VM, and is labelled as such.
- Teardown checklist after every block: EC2 terminated, RDS deleted,
  S3 buckets emptied/deleted, Lambda functions removed, budget checked.
- Export run-audit logs before deleting anything.

## Fallback if no AWS credits are available
Oracle Cloud Always Free (Arm VM, object storage, MySQL) can host a
cloud-agnostic version, but then the paper must be reframed away from AWS.
That is a weaker fit for the current title, so it is Plan B only.
