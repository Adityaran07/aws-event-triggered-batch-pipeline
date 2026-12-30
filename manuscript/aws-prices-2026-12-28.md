# AWS published prices, ap-south-1 (Mumbai), accessed 28 Dec 2026

All prices USD, on-demand list, before tax (GST extra for Indian accounts), free tier excluded from unit rates.

| Item | Price | Unit | Region scope |
|---|---|---|---|
| Lambda requests | 0.20 | per 1M requests | Same in ap-south-1 as US East |
| Lambda duration x86, first tier (first 6B GB-s/month) | 0.0000166667 | per GB-second | Same in ap-south-1 as US East |
| Lambda duration x86, next 9B GB-s/month | 0.000015 | per GB-second | Tiered, per region aggregate |
| Lambda duration x86, over 15B GB-s/month | 0.0000133334 | per GB-second | Tiered, per region aggregate |
| S3 Standard storage, first 50 TB/month | 0.025 | per GB-month | ap-south-1 specific (US East 0.023) |
| S3 Standard storage, next 450 TB/month | 0.024 | per GB-month | ap-south-1 specific |
| S3 Standard storage, over 500 TB/month | 0.023 | per GB-month | ap-south-1 specific |
| S3 PUT/COPY/POST/LIST (Tier 1) | 0.005 | per 1,000 requests | ap-south-1 (same as US East) |
| S3 GET/SELECT/other (Tier 2) | 0.0004 | per 1,000 requests | ap-south-1 (same as US East) |
| EC2 t3.micro Linux on-demand | 0.0112 | per hour (per-second billing, 60s min) | ap-south-1 specific (US East 0.0104) |
| EC2 T3 Unlimited CPU credits (Linux) | 0.05 | per vCPU-hour | Same all regions (official EC2 page) |
| EBS gp3 storage | 0.0912 | per GB-month provisioned | ap-south-1 specific (US East 0.08) |
| EBS gp3 extra IOPS above 3,000 baseline | 0.0057 | per provisioned IOPS-month | ap-south-1 specific |
| EBS gp3 extra throughput above 125 MB/s baseline | 0.0456 | per provisioned MB/s-month | ap-south-1 specific |
| RDS db.t4g.micro MySQL Single-AZ instance | 0.021 | per hour | ap-south-1 specific |
| RDS MySQL gp3 storage Single-AZ | 0.131 | per GB-month provisioned | ap-south-1 specific |
| RDS MySQL gp2 storage Single-AZ | 0.131 | per GB-month provisioned | ap-south-1 specific |

Free tier notes: Lambda 1M requests + 400,000 GB-seconds/month always free.

## Sources (accessed 28 Dec 2026)
- AWS Lambda Pricing: https://aws.amazon.com/lambda/pricing (official; request/duration table and free tier read directly)
- Amazon S3 Pricing: https://aws.amazon.com/s3/pricing/ (official; region selector table not rendered in text fetch, default-region values 0.023/GB etc. seen in search extract)
- EC2 On-Demand Instance Pricing: https://aws.amazon.com/ec2/pricing/on-demand/ (official; per-second billing and T3 Unlimited credit price read directly; instance table behind region selector)
- Amazon EBS Pricing: https://aws.amazon.com/ebs/pricing (official; gp3 baseline 3,000 IOPS/125 MB/s and per-second billing read directly; example uses 0.08 region)
- AWS Price List API regional files documented at https://aws.amazon.com/blogs/aws/aws-price-list-api-update-regional-price-lists/

## Verification status / caveats
- Lambda values: read on official page; ap-south-1 equality corroborated by multiple Dec 2026 price-list-derived sources stating Mumbai matches US East for Lambda requests/duration.
- S3/EC2/EBS ap-south-1 values: official pricing pages load region tables via selector not captured in text fetch, so Mumbai values are corroborated across several independent Nov-Dec 2026 sources that state they pulled the AWS Price List ap-south-1 files (S3 0.025, PUT 0.005, GET 0.0004; t3.micro 0.0112; gp3 0.0912). Treat as corroborated, not directly read off the official selector; re-confirm in AWS Pricing Calculator (region Asia Pacific Mumbai) before submission if exactness is challenged.
- Conflicting low-quality sources seen (S3 PUT 0.0055, gp3 0.096, t3.micro 0.0104 for Mumbai) were rejected: 0.096 is Singapore gp3, 0.0104 is US East t3.micro.

## Official Price List verification, 28 Dec 2026 (no login)
Verified against the official AWS Price List API regional offer files for ap-south-1
(the same published price data the AWS Pricing Calculator draws on), accessed 28 Dec 2026:
- Lambda: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/current/ap-south-1/index.json (offer version 20261210235912, published 2026-12-10)
- S3: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/ap-south-1/index.json (version 20261214230727, published 2026-12-14)
- EC2/EBS: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-south-1/index.csv (file last modified 2026-12-24)
- RDS: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonRDS/current/ap-south-1/index.json (version 20261218175724, published 2026-12-18)

Result: **no differences from the table above.** Confirmed directly from ap-south-1
usage types: Lambda APS3-Request $0.0000002/request (= $0.20/1M);
APS3-Lambda-GB-Second tiers 0.0000166667 / 0.000015 / 0.0000133334 per GB-s;
S3 APS3-TimedStorage-ByteHrs 0.025 / 0.024 / 0.023 per GB-Mo;
APS3-Requests-Tier1 $0.005/1,000 PUT/COPY/POST/LIST;
APS3-Requests-Tier2 $0.004/10,000 GET (= $0.0004/1,000, same as table);
EC2 APS3-BoxUsage:t3.micro On Demand Linux $0.0112/hr;
APS3-CPUCredits:t3 Linux $0.05/vCPU-hour (Windows $0.096, not used);
APS3-EBS:VolumeUsage.gp3 $0.0912/GB-Mo;
APS3-EBS:VolumeP-IOPS.gp3 $0.0057/IOPS-Mo;
APS3-EBS:VolumeP-Throughput.gp3 $0.0456/provisioned MiBps-month.
New RDS rows added from the same check: APS3-InstanceUsage:db.t4g.micro MySQL
Single-AZ $0.021/hr; APS3-RDS:GP3-Storage and GP2-Storage MySQL Single-AZ
$0.131/GB-Mo each. The earlier "corroborated, not directly read" caveat for
S3/EC2/EBS Mumbai values is now superseded by this direct price-list read.
