# Execution environments (recorded 28 Dec 2026)

## Local baseline (local_block1, local_block2)
- Machine: shared VM, AMD EPYC 9D25 126-Core Processor, 4 vCPUs visible
  (1 thread/core), 7.8 GiB RAM, x86_64
- OS: Ubuntu 24.04.5 LTS, kernel 7.0.0-58-generic
- Python: 3.12.3 (local_block2 records python_version/platform per run;
  local_block1 ran on the same machine/interpreter)
- Note: shared-tenancy VM; small-size (10k) timings are noisy, wide IQRs.

## EC2 batch
- Instance: t3.micro (2 vCPU burstable, 1 GiB RAM), Amazon Linux 2023,
  ap-south-1. Python version was NOT captured in the first EC2 block
  records; run_local.py now records python_version/platform in every
  record, so the v2 EC2 rerun will capture it. Do not state an EC2
  Python version in the manuscript until that rerun lands.

## Lambda event-driven
- Runtime: Python 3.12 (x86_64), memory 512 MB in block 2
  (memory sweep 1024/1769 MB pending), timeout 2 min, ap-south-1.
