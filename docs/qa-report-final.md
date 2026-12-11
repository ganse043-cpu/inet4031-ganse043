# Capstone Data Science QA

Author and tester: Otto Ganser

## Week 11 Data Quality

| Test | How I checked it | Expected result | Actual result |
|---|---|---|---|
| Row count | Counted the rows exported from `capstone_tickets`. | At least 10,000 rows. The generator targets 12,000. | Pass. The export contained 12,000 tickets. |
| Date coverage | Compared the earliest and latest `created_at` values. | At least 90 days of coverage. | Pass. The export covered 111.984 days. |
| Categories | Counted rows with missing, blank, or unrecognized categories. | Zero invalid categories. | Pass. There were 0 invalid categories. |
| Closed tickets | Counted closed tickets with a missing `resolved_at`. | Every closed ticket has a resolution timestamp. | Pass. All 11,982 closed tickets had a resolution timestamp. |
| Resolution timestamps | Checked that closed tickets resolved after creation and by the snapshot date, and that open and in-progress tickets had no resolution timestamp. | Zero violations. | Pass. There were 0 violations. |
| Repeatability | Ran the generator and PostgreSQL export twice and compared the SHA-256 hashes. Checked ticket IDs for duplicates. | Identical exports with unique ticket IDs. | Pass. Both hashes matched and there were 0 duplicate ticket IDs. |

## Week 12 Pipeline Verification

I ran `bash capstone/data-science/run_pipeline.sh` from the repository root. The PostgreSQL export passed the data quality checks. The analysis counted 12,000 tickets, including 11,982 closed tickets.

One run regenerated all three summary CSVs, all three PNG charts, and `statistical_check.md`. The Mann–Whitney U test returned U = 5,140,907.5 (p < 0.001). In the synthetic dataset, closed network tickets generally took longer to resolve than closed login and access tickets.

## Week 12 Pipeline Verification

- Ran `bash capstone/data-science/run_pipeline.sh` from the repository root.
- PostgreSQL export and data quality checks passed. The analysis counted 12,000 tickets, including 11,982 closed tickets.
- One run regenerated all three summary CSVs, all three PNG charts, and `statistical_check.md`.
- The Mann–Whitney U test returned U = 5,140,907.5 (p < 0.001).

## Week 13 Proof of Life

I ran `bash capstone/data-science/run_pipeline.sh` from the repository root on my original Ubuntu VM. The command loaded and exported the synthetic PostgreSQL data, passed the data quality checks, and regenerated the three summary CSVs, three PNG charts, and statistical check.

| Check | Result |
|---|---|
| Data quality and row counts | Pass. The analysis counts matched `data_quality.csv` with 12,000 total tickets and 11,982 closed tickets. |
| Statistical check | Pass. The Mann–Whitney U test returned U = 5,140,907.5, p < 0.001. |
| Staffing calculation | Pass. The four-week window contained 3,480 tickets. The busiest weekday hour was 11:00–12:00 UTC, with an average of 14.55 arrivals. |
| Fresh VM rebuild | Pass on `inet4031rebuild` after the fixes in the [rebuild gap log](../capstone/data-science/REBUILD-GAPS.md). The backup restored successfully, `/health` returned `{"status":"ok"}`, and one pipeline run regenerated the outputs with 12,000 total tickets and 11,982 closed. |