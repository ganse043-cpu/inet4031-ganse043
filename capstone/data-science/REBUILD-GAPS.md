# Fresh VM Rebuild Gap Log

**Rebuild status:** Pending.

The pipeline passed on the original Ubuntu VM. The fresh VM test will verify that the repository and runbook are sufficient to recreate the stack and regenerate the analysis.

| Rebuild check | Expected result | Actual result |
|---|---|---|
| Clone and deploy on a fresh Ubuntu VM | k3s node is ready, and the database and web deployments roll out | Pending |
| Check the web application | `/health` returns `{"status":"ok"}` | Pending |
| Run the capstone pipeline | QA passes and the analysis counts match `data_quality.csv` | Pending |
| Verify generated outputs | All summary CSVs, PNG charts, and the statistical check are regenerated | Pending |

## Gaps and fixes

| Step or command | What happened | Fix or PR | Retest result |
|---|---|---|---|
| Pending fresh VM test | | | |