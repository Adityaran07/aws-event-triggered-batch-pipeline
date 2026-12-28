# Failure and recovery experiment (28 Dec 2026, local)

Script: `experiments/failure_recovery.py`; raw results:
`experiments/results/failure_recovery.json`. Input: 100,000-row v2 synthetic
file (seed 42); clean load = 96,949 rows. Compared: idempotent PK +
INSERT OR IGNORE vs plain INSERT into no-PK table. Local SQLite only; this
tests loading semantics, not cross-instance Lambda coordination (ephemeral
/tmp SQLite cannot coordinate concurrent environments; durable shared store
such as RDS remains future work and must be stated as such).

| Scenario | Idempotent PK | No-PK plain INSERT |
|---|---|---|
| Crash after 50k loaded, single transaction (current pipeline commit semantics), then rerun | 0 rows survived crash (full rollback); recovery loaded 96,949; duplicates 0; lost 0 | Same: 0 survived; recovery 96,949; duplicates 0; lost 0 |
| Crash after 50k, partial commits every 10k, then rerun whole file | 50,000 survived; recovery loaded remaining 46,949; duplicates 0; lost 0 | 50,000 survived; recovery reloaded 96,949; **50,000 duplicate rows**; lost 0 |
| Duplicate redelivery x3 | Loaded 96,949 / 0 / 0; duplicates 0 | Loaded 96,949 each time; **193,898 duplicate rows** (table 290,847) |
| Truncated file (40% bytes) then full redelivery | Truncated loaded 38,763, no error (partial last line quarantined/ignored by parser path); recovery loaded 58,186; duplicates 0; lost 0 | Truncated 38,763; recovery reloaded 96,949; **38,763 duplicates**; lost 0 |
| Schema drift: `price` renamed `unit_price`, 10k rows | Loaded 0; quarantined 10,000 (missing_price 9,967, missing_symbol 33) | Identical (validation independent of load mode) |

Takeaways: (1) single-transaction file load makes crash recovery trivially
safe in both modes at the cost of reprocessing the whole file; (2) once
partial commits exist (the realistic production setting), only the PK
idempotent load recovers without duplicates; (3) validation quarantines
schema drift wholesale rather than loading corrupt rows; (4) no scenario
lost rows after full-file redelivery.

## Failure-mode distinctions (for manuscript wording)
- **Processing failure** (crash mid-load, single transaction): atomicity,
  not idempotency, provides safety; whole file rolls back in both modes.
  Recovery cost = full reprocess. Do not credit idempotency here.
- **Partial commit** (chunked commits, crash, rerun): the only crash mode
  where duplicate prevention is load-bearing; PK idempotent load recovers
  exactly (0 duplicates), no-PK creates 50,000 duplicates.
- **Event redelivery** (same file delivered 3x, no crash): at-least-once
  delivery simulation at file level; PK loads 0 on redelivery, no-PK
  triples the table. This is simulated redelivery, not observed AWS
  retry behaviour; warm-container reuse in Lambda block 1 was an
  incidental observation, not redelivery evidence.
- **Duplicate prevention** is a property of the durable store's primary
  key + INSERT OR IGNORE, exercised here against a persistent local
  SQLite file. It does not by itself give cross-instance exactly-once:
  concurrent Lambda environments each with ephemeral /tmp SQLite cannot
  coordinate; a shared durable store (RDS/DynamoDB conditional writes)
  is required for that claim, untested here.
- **Fresh-environment recovery**: handler deletes stale /tmp DB per
  invocation, so a fresh/warm environment starts empty and reloads the
  file fully; correctness then depends on downstream durable-store
  deduplication, not on retained ephemeral state. Truncated-file +
  full-redelivery scenario models the fresh-start path locally:
  0 duplicates/lost with PK, 38,763 duplicates without.
