# Reference verification — 28 Dec 2026

Method: DOI/publisher page opened where accessible; where publisher
returned 403/503/empty (ACM, IEEE, Springer, VLDB), Crossref/OpenAlex
publisher-deposited metadata for the same DOI was checked, plus title
search for refs 8 and 29. Authors/title/venue/year/DOI compared with
references.md. Fixes below were applied to references.md.

| # | Verdict | Note |
|---|---|---|
| 1 | PASS | Applied Sciences 11(1):191; online 28 Dec 2020, issue year 2021 as cited |
| 2 | PASS | EDBT 2025, 935-948, authors match |
| 3 | PASS | CCIS 2113, 60-72, 2024 |
| 4 | PASS | Middleware '21, DOI matches (pp. 64-78) |
| 5 | PASS | J. Systems Research 1(1), 2021 |
| 6 | PASS | TPDS 32(3), 615-632, 2021 |
| 7 | PASS | IC2E 2022, 67-78 |
| 8 | FIX | DOI was wrong (404): corrected 10.1145/3491204.3527465 -> 10.1145/3491204.3543506, added pp. 69-75 |
| 9 | PASS | TSC 16(2), 1522-1539, 2023 |
| 10 | PASS | WoSC '23, 7-12 |
| 11 | PASS | SPE 53(10), 1853-1886 |
| 12 | PASS | LNBIP 500, 456-470, 2024 |
| 13 | PASS | TCC 12(4), 1172-1185 |
| 14 | FIX | Added 54(11s), 1-32 |
| 15 | FIX | Added TSE 48(10), 4152-4166 (online 2021, issue 2022); expand et al. in final bib |
| 16 | FIX | Added 11(2), 233-247; expand et al. in final bib |
| 17 | FIX | Added VLDB J. 33(2), 507-541 (online 2023, issue 2024) |
| 18 | FIX | Added IEEE Access 11, 85333-85350 |
| 19 | PASS | CIDR 2021 PDF header exact |
| 20 | FIX | Added PVLDB 13(12), 3411-3424; expand et al. in final bib |
| 21 | PASS | Computers 13(7):183 |
| 22 | FIX | Added SN Comput. Sci. 5:449 |
| 23 | FIX | Added Information Systems 127:102460; Zulkernine, F. (no H.) |
| 24 | FIX | Added 6(4), 309-334 |
| 25 | PASS | Frontiers citation line exact |
| 26 | FIX | Added EDBT 2021 pp. 61-72 |
| 27 | FIX | Added KDD '23 pp. 4991-5003; expand et al. in final bib |
| 28 | FIX | Added CIKM '23 pp. 2198-2207 |
| 29 | PASS | IEEE Data Eng. Bull. 44(1), 51-65 (bulletin TOC) |
| 30 | PASS | Sensors 21(17):5834 |
| 31 | FIX | Added CHI '21 pp. 1-15; expand et al. in final bib |
| 32 | FIX | Added ICDE 2021 pp. 13-24 |
| 33 | FIX | Added Computing Open 2:2430001; authors confirmed |
| 34 | FIX | Added JDIQ 15(2), 1-39 |
| 35 | FIX | Added JSS 207:111855 |
| 36 | FIX | Venue exact: SysML 2019 |
| 37 | PASS | PVLDB 11(12), 1781-1794 |
| 38 | FIX | Added PACMPL 7(POPL), 367-395 |
| 39 | FIX | Added EuroSys 2020 pp. 1-15 |
| 40 | FIX | Added SIGMOD '21 pp. 1637-1650 |
| 41 | FIX | Added PVLDB 10(12), 1718-1729 |
| 42 | FIX | Added IEEE Access 10, 63422-63441 |
| 43 | PASS | AWS Lambda Pricing page live, content matches |
| 44 | PASS | AWS Glue Data Quality page live (Deequ/DQDL/quarantine) |
| 45 | FIX | Title case corrected to publisher heading |
| 46 | FIX | Title case corrected; 0.18 docs URL live |

'foundational' tags removed (refs 16, 20, 36, 37, 41 and intro line).
No unverifiable references remain. Remaining for final formatting:
expand 'et al.' author lists (15, 16, 20, 27, 31) in the manuscript
bibliography and mirror the ref-8 DOI fix there.
