# References — Cost, Latency and Reliability Trade-offs in Event-Driven and Batch Cloud Data Pipelines

Verified 28 Dec 2026 via web search/open of publisher, DOI, or official documentation pages. 46 references, grouped by theme. Mostly 2021–2026; a few pre-2021 works are included. Re-check bibliographic details (volume/pages) against the publisher page before final submission formatting.

## A. Serverless / Lambda performance and cost

1. Pogiatzis, A., & Samakovitis, G. (2021). An Event-Driven Serverless ETL Pipeline on AWS. *Applied Sciences*, 11(1), 191. https://doi.org/10.3390/app11010191 — Closest prior work: S3-triggered Lambda ETL evaluated for performance, delivery reliability, payload limits, and cost.
2. Bodner, T., Radig, T., Justen, D., Ritter, D., & Rabl, T. (2025). An Empirical Evaluation of Serverless Cloud Infrastructure for Large-Scale Data Processing. *EDBT 2025*, 935–948. https://doi.org/10.48786/edbt.2025.76 — Benchmarks AWS serverless compute/network/storage; identifies variability and serverless-vs-VM cost break-even points.
3. Allen, C., Li, X., Abdelfattah, A. S., Cerny, T., & Taibi, D. (2024). Comparing Cost and Performance of Microservices and Serverless in AWS: EC2 vs Lambda. *SDSC 2023 Revised Selected Papers*, CCIS 2113, 60–72. https://doi.org/10.1007/978-3-031-61816-1_5 — Direct EC2 vs Lambda response-time and operating-cost comparison across request volumes.
4. Copik, M., Kwasniewski, G., Besta, M., Podstawski, M., & Hoefler, T. (2021). SeBS: A Serverless Benchmark Suite for Function-as-a-Service Computing. *Middleware '21*. https://doi.org/10.1145/3464298.3476133 — Reproducible FaaS benchmarking methodology: performance, cold starts, reliability, invocation cost.
5. Raza, A., Matta, I., Akhtar, N., Kalavri, V., & Isahagian, V. (2021). SoK: Function-as-a-Service: From an Application Developer's Perspective. *Journal of Systems Research*, 1(1). https://doi.org/10.5070/sr31154815 — Systematizes measurement evidence on FaaS performance, configuration, and cost.
6. Lin, C., & Khazaei, H. (2021). Modeling and Optimization of Performance and Cost of Serverless Applications. *IEEE Transactions on Parallel and Distributed Systems*, 32(3), 615–632. https://doi.org/10.1109/TPDS.2020.3028841 — Analytical basis for jointly modeling serverless latency and monetary cost.
7. Pfandzelter, T., Henning, S., Schirmer, T., Hasselbring, W., & Bermbach, D. (2022). Streaming vs. Functions: A Cost Perspective on Cloud Event Processing. *IEEE IC2E 2022*, 67–78. https://doi.org/10.1109/IC2E55432.2022.00015 — Function-based vs streaming event processing from a cost perspective.
8. Lambion, D., Schmitz, R., Cordingly, R., Heydari, N., & Lloyd, W. (2022). Characterizing X86 and ARM Serverless Performance Variation: A Natural Language Processing Case Study. *ICPE '22 Companion*, 69–75. https://doi.org/10.1145/3491204.3543506 — Lambda performance variation and cost across architectures and regions.
9. Li, Y., Lin, Y., Wang, Y., Ye, K., & Xu, C. (2023). Serverless Computing: State-of-the-Art, Challenges and Opportunities. *IEEE Transactions on Services Computing*, 16(2), 1522–1539. https://doi.org/10.1109/TSC.2022.3166553 — Review of startup latency, scheduling, isolation, and resource cost.
10. Chen, X., Hung, L.-H., Cordingly, R., & Lloyd, W. (2023). X86 vs. ARM64: An Investigation of Factors Influencing Serverless Performance. *WoSC '23*, 7–12. https://doi.org/10.1145/3631295.3631394 — 18 Lambda functions benchmarked for runtime, variance, and hosting cost.
11. Denninnart, C., Chanikaphon, T., & Amini Salehi, M. (2023). Efficiency in the Serverless Cloud Paradigm: A Survey on the Reusing and Approximation Aspects. *Software: Practice and Experience*, 53(10), 1853–1886. https://doi.org/10.1002/spe.3233 — Function reuse/approximation effects on QoS, resources, and cost.
12. Hamza, M., Akbar, M. A., & Capilla, R. (2024). Understanding Cost Dynamics of Serverless Computing: An Empirical Study. *ICSOB 2023*, LNBIP 500, 456–470. https://doi.org/10.1007/978-3-031-53227-6_32 — When serverless is cost-effective: unpredictable vs certain high-scale workloads.
13. Schirmer, T., Scheuner, J., Pfandzelter, T., & Bermbach, D. (2024). FUSIONIZE++: Improving Serverless Application Performance Using Dynamic Task Inlining and Infrastructure Optimization. *IEEE Transactions on Cloud Computing*, 12(4), 1172–1185. https://doi.org/10.1109/TCC.2024.3451108 — Function composition and infrastructure configuration jointly affect performance and cost.
14. Shafiei, H., Khonsari, A., & Mousavi, P. (2022). Serverless Computing: A Survey of Opportunities, Challenges, and Applications. *ACM Computing Surveys*, 54(11s), 1–32. https://doi.org/10.1145/3510611 — Pay-as-you-go scaling, state, scheduling, pricing and cost-prediction challenges.
15. Eismann, S., et al. (2022). The State of Serverless Applications: Collection, Characterization, and Community Consensus. *IEEE Transactions on Software Engineering*, 48(10), 4152–4166. https://doi.org/10.1109/TSE.2021.3113940 — When serverless is suitable and how adopters build such applications.
16. Villamizar, M., et al. (2017). Cost comparison of running web applications in the cloud using monolithic, microservice, and AWS Lambda architectures. *Service Oriented Computing and Applications*, 11(2), 233–247. https://doi.org/10.1007/s11761-017-0208-y — Early empirical Lambda-vs-server cost comparison.

## B. Event-driven vs batch, pipeline architecture, lakehouse

17. Fragkoulis, M., Carbone, P., Kalavri, V., & Katsifodimos, A. (2024). A survey on the evolution of stream processing systems. *The VLDB Journal*, 33(2), 507–541. https://doi.org/10.1007/s00778-023-00819-8 — Out-of-order data, state, fault tolerance, exactly-once in streaming systems.
18. Raptis, T. P., & Passarella, A. (2023). A Survey on Networked Data Streaming With Apache Kafka. *IEEE Access*, 11, 85333–85350. https://doi.org/10.1109/ACCESS.2023.3303810 — Kafka event streaming reliability/optimisation trade-offs for ingestion.
19. Armbrust, M., Ghodsi, A., Xin, R., & Zaharia, M. (2021). Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics. *CIDR 2021*. https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf — Warehouse guarantees and schema enforcement on low-cost object storage such as S3.
20. Armbrust, M., Das, T., Sun, L., et al. (2020). Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores. *PVLDB*, 13(12), 3411–3424. https://doi.org/10.14778/3415478.3415560 — Transaction log for atomic updates, upserts/merges, streaming ingest over S3-like stores.
21. Azzabi, S., Alfughi, Z., & Ouda, A. (2024). Data Lakes: A Survey of Concepts and Architectures. *Computers*, 13(7), 183. https://doi.org/10.3390/computers13070183 — Data-lake architectures and evolution toward lakehouses.
22. Schneider, J., Gröger, C., Lutsch, A., Schwarz, H., & Mitschang, B. (2024). The Lakehouse: State of the Art on Concepts and Technologies. *SN Computer Science*, 5, 449. https://doi.org/10.1007/s42979-024-02737-0 — Lakehouse requirements; avoiding replication and high operational cost.
23. Harby, A. A., & Zulkernine, F. (2025). Data Lakehouse: A survey and experimental study. *Information Systems*, 127, 102460. https://doi.org/10.1016/j.is.2024.102460 — Experimental comparison of lake, warehouse, and Delta lakehouse query performance.
24. Janssen, N., Ilayperuma, T., Jayasinghe, J., Bukhsh, F., & Daneva, M. (2024). The evolution of data storage architectures: examining the secure value of the Data Lakehouse. *Journal of Data, Information and Management*, 6(4), 309–334. https://doi.org/10.1007/s42488-024-00132-1 — Warehouse vs lake vs lakehouse strengths/weaknesses for architecture selection.

## C. Data quality validation and quarantine

25. Ehrlinger, L., & Wöß, W. (2022). A Survey of Data Quality Measurement and Monitoring Tools. *Frontiers in Big Data*, 5:850611. https://doi.org/10.3389/fdata.2022.850611 — Profiling, quality dimensions/metrics, automated monitoring tools.
26. Redyuk, S., Kaoudi, Z., Markl, V., & Schelter, S. (2021). Automating Data Quality Validation for Dynamic Data Ingestion. *EDBT 2021*, 61–72. https://doi.org/10.5441/002/edbt.2021.07 — Novelty-detection validation for periodically ingested batches; self-adapts to change.
27. Tu, D., et al. (2023). Auto-Validate by-History: Auto-Program Data Quality Constraints to Validate Recurring Data Pipelines. *KDD '23*, 4991–5003. https://doi.org/10.1145/3580305.3599776 — Auto-generated validation constraints from pipeline history to catch drift.
28. Shankar, S., Fawaz, L., Gyllstrom, K., & Parameswaran, A. G. (2023). Automatic and Precise Data Validation for Machine Learning. *CIKM '23*, 2198–2207. https://doi.org/10.1145/3583780.3614786 — Partition-summarisation validation with fewer false-positive alerts.
29. Biessmann, F., Golebiowski, J., Rukat, T., Lange, D., & Schmidt, P. (2021). Automated Data Validation in Machine Learning Systems. *IEEE Data Engineering Bulletin*, 44(1), 51–65. https://www.amazon.science/publications/automated-data-validation-in-machine-learning-systems — Survey of validation dimensions/solutions (TFX, Deequ) across pipeline stages.
30. Zhang, L., Jeong, D., & Lee, S. (2021). Data Quality Management in the Internet of Things. *Sensors*, 21(17), 5834. https://doi.org/10.3390/s21175834 — Quality frameworks/dimensions/metrics for streaming data.
31. Sambasivan, N., et al. (2021). "Everyone Wants to Do the Model Work, Not the Data Work": Data Cascades in High-Stakes AI. *CHI '21*, 1–15. https://doi.org/10.1145/3411764.3445518 — Upstream quality issues compound downstream; motivates early quarantine.
32. Li, P., Rao, X., Blase, J., Zhang, Y., Chu, X., & Zhang, C. (2021). CleanML: A Study for Evaluating the Impact of Data Cleaning on ML Classification Tasks. *IEEE ICDE 2021*, 13–24. https://doi.org/10.1109/ICDE51399.2021.00009 — Impact of missing values, duplicates, inconsistencies, outliers downstream.
33. Brahmia, Z., Grandi, F., & Oliboni, B. (2024). A Literature Review on Schema Evolution in Databases. *Computing Open*, 2, 2430001. https://doi.org/10.1142/s2972370124300012 — Schema-change approaches relevant to schema drift in pipelines.
34. Priestley, M., O'Donnell, F., & Simperl, E. (2023). A Survey of Data Quality Requirements That Matter in ML Development Pipelines. *Journal of Data and Information Quality*, 15(2), 1–39. https://doi.org/10.1145/3592616 — Stage-specific quality requirements; where checks/quarantine should occur.
35. Foidl, H., Golendukhina, V., Ramler, R., & Felderer, M. (2024). Data pipeline quality: Influencing factors, root causes of data-related issues, and processing problem areas for developers. *Journal of Systems and Software*, 207, 111855. https://doi.org/10.1016/j.jss.2023.111855 — Why pipelines fail/deliver poor data, esp. ingestion/cleaning/integration.
36. Breck, E., Polyzotis, N., Roy, S., Whang, S. E., & Zinkevich, M. (2019). Data Validation for Machine Learning. *SysML 2019*. https://mlsys.org/Conferences/2019/doc/2019/167.pdf — TFX/TensorFlow Data Validation: schema-based anomaly detection at scale.
37. Schelter, S., Lange, D., Schmidt, P., Celikel, M., Biessmann, F., & Grafberger, A. (2018). Automating Large-Scale Data Quality Verification. *PVLDB*, 11(12), 1781–1794. https://doi.org/10.14778/3229863.3229867 — Deequ: declarative "unit tests for data" on Spark, anomaly detection on quality series.

## D. Idempotency, exactly-once, fault tolerance

38. Kallas, K., Zhang, H., Alur, R., Angel, S., & Liu, V. (2023). Executing Microservice Applications on Serverless, Correctly. *Proc. ACM Program. Lang.*, 7(POPL), 367–395. https://doi.org/10.1145/3571206 — Exactly-once execution on retry-prone serverless platforms.
39. Sreekanti, V., Wu, C., Chhatrapati, S., Gonzalez, J. E., Hellerstein, J. M., & Faleiro, J. M. (2020). A Fault-Tolerance Shim for Serverless Computing. *EuroSys 2020*, 1–15. https://doi.org/10.1145/3342195.3387535 — Retries plus idempotence alone are insufficient for exactly-once with side effects.
40. Silvestre, P. F., Fragkoulis, M., Spinellis, D., & Katsifodimos, A. (2021). Clonos: Consistent Causal Recovery for Highly-Available Streaming Dataflows. *SIGMOD '21*, 1637–1650. https://doi.org/10.1145/3448016.3457320 — Exactly-once recovery and output deduplication for streaming dataflows.
41. Carbone, P., Ewen, S., Fóra, G., Haridi, S., Richter, S., & Tzoumas, K. (2017). State Management in Apache Flink: Consistent Stateful Distributed Stream Processing. *PVLDB*, 10(12), 1718–1729. https://doi.org/10.14778/3137765.3137777 — Checkpointing/consistent recovery for exactly-once stream processing.
42. Rehman, A. U., Aguiar, R. L., & Barraca, J. P. (2022). Fault-Tolerance in the Scope of Cloud Computing. *IEEE Access*, 10, 63422–63441. https://doi.org/10.1109/ACCESS.2022.3182211 — Cloud fault-tolerance methods for availability/reliability and recovery design.

## E. Authoritative AWS documentation and pricing (accessed 28 Dec 2026)

43. Amazon Web Services. AWS Lambda Pricing. https://aws.amazon.com/lambda/pricing — Request and GB-second duration pricing for the cost model.
44. Amazon Web Services. AWS Glue Data Quality. *AWS Glue Developer Guide*. https://docs.aws.amazon.com/glue/latest/dg/glue-data-quality.html — Managed Deequ-based DQDL rules, quality scores, quarantining failed records.
45. Amazon Web Services. Capturing records of Lambda asynchronous invocations. *AWS Lambda Developer Guide*. https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-retain-records.html — On-failure destinations/DLQs for retaining failed async events.
46. Great Expectations. Great Expectations overview. https://docs.greatexpectations.io/docs/0.18/reference/learn/conceptual_guides/gx_overview/ — Declarative Expectations/suites/Checkpoints for batch validation.

## Related-work comparison (closest works)

| System / work | Approach | Validation / quarantine? | Idempotency / exactly-once? | Cost model? | Limitation vs this paper |
|---|---|---|---|---|---|
| Pogiatzis & Samakovitis (2021) | Event-driven serverless ETL on AWS (S3/Lambda) | No row-level quarantine | Delivery reliability discussed; no idempotent load test | Yes, scalability/cost | No batch/EC2 or local baseline; no validation/idempotency ablations |
| Bodner et al. (2025) | Serverless infra benchmarks for large-scale data processing | No | No | Yes, break-even vs VM | Large-scale focus; no data-quality or duplicate-load semantics |
| Allen et al. (2024) | EC2 containers vs Lambda microservices | No | No | Yes | Web/microservice workload, not ETL file ingestion |
| Pfandzelter et al. (2022) | Streaming vs functions cost comparison | No | No | Yes | Event processing cost only; no ETL correctness/quality |
| Copik et al. SeBS (2021) | FaaS benchmark suite/methodology | No | No | Invocation cost | General FaaS, not data pipelines |
| Schelter et al. Deequ (2018) | Declarative data-quality verification on Spark | Yes, metrics/anomaly detection | No | No | Batch Spark scale; no serverless cost/latency trade-off |
| Breck et al. TFDV (2019) | Schema-based ML data validation | Yes, anomaly detection | No | No | ML training data; no ingestion idempotency or cloud cost |
| Redyuk et al. (2021) | Novelty-detection validation for dynamic ingestion | Yes, adaptive | No | No | Validation only; no execution-model comparison |
| Sreekanti et al. (2020) | Fault-tolerance shim for serverless | No | Yes, exactly-once side effects | Partial | General serverless apps; not ETL/quarantine/cost-per-GB |
| Kallas et al. (2023) | Correct serverless microservice execution | No | Yes, exactly-once | No | Programming-model correctness; no data pipeline evaluation |
| **This paper** | Lambda event-driven vs EC2 batch vs local, same pipeline core | Yes, row-level quarantine with reason codes | Yes, idempotent load + rerun/duplicate tests | Yes, dated ap-south-1 pricing, cost/GB | Small-team scale (10k–500k rows); synthetic data; SQLite sink in Lambda block |

## Gaps / notes for drafting

- Small-team/low-cost data engineering as a named research topic is thin in peer-reviewed venues; cover it via serverless cost-dynamics (Hamza et al.), Eismann et al. suitability, and AWS pricing docs rather than forcing weak citations.
- No verified peer-reviewed source was found that combines all four: Lambda-vs-batch ETL + row quarantine + idempotent load + cost/GB. That combination is the paper's defensible gap; state it as "to our knowledge" with the table above.
- Add dated AWS EC2/S3/RDS pricing pages at cost-model time (accessed-date citations), same style as ref 43.
