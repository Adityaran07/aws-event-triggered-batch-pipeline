# Manuscript v3 tables (28 Dec 2026)
Source of truth: main.tex. Lambda 1769MB n=15 medians 0.870s (100k) /
4.504s (500k), warm billed ~1050/4800ms, cold init 111ms, max mem 378MB;
512MB extra round medians 3.201/16.222s, cold init 107ms. Sweep other cells
n=5. RDS repeat x3 full validation: valid 96,949, PK stays 96,949 all cycles
seq+concurrent, noPK 96,949->193,898->387,796 each cycle, no errors.
Pricing verified official Price List ap-south-1, no differences; RDS
db.t4g.micro $0.021/hr. Scheduled EC2 = modelled scenario only; measured =
event-triggered Lambda vs self-terminating EC2 vs local. Lambda 1769MB cost
$0.000030/$0.000138 per run; break-even 59,100/mo vs always-on, 2,400/mo vs
modelled scheduled (500k). Arpan TODO work email remains submission blocker.
