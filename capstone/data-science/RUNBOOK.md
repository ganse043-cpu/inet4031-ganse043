# Capstone Data Science Runbook

This runbook covers how to run, verify, and rebuild the Harborlight Logistics ticket analysis on an Ubuntu VM. Run the commands from the repository root unless a step says otherwise.

## Run the pipeline

1. Confirm PostgreSQL is ready and out of recovery.

   ```bash
   kubectl rollout status deployment/db --timeout=120s &&
   ./week-10/sql.sh "SELECT pg_is_in_recovery();"
   ```

   The rollout should succeed, and the SQL query should return `f`.

2. Create the Python virtual environment and install the dependencies.

   ```bash
   python3 -m venv ~/data-science-venv &&
   ~/data-science-venv/bin/python -m pip install \
     -r capstone/data-science/requirements.txt
   ```

   If Ubuntu reports that `ensurepip` is unavailable, install the `venv` package for the installed Python version and retry. On my original VM, the package was `python3.14-venv`.

3. If the VM contains existing application data, run the Week 9 backup and check that it succeeds before loading data.

   ```bash
   ./week-9/backup.sh
   ```

4. Run the full pipeline.

   ```bash
   bash capstone/data-science/run_pipeline.sh
   ```

   The script reloads the synthetic rows into `public.capstone_tickets`, exports and validates them, and runs the analysis. The Flask application uses its own `public.tickets` table.

## Verify the results

A successful run prints `QA passed` and `Total tickets counted: 12000`. The analysis should count 11,982 closed tickets. The `relation "capstone_tickets" already exists, skipping` notice is expected on repeat runs.

Check the output directory:

```bash
ls -lt capstone/data-science/output/
cat capstone/data-science/output/data_quality.csv
```

| Output | What to verify |
|---|---|
| `data_quality.csv` and `capstone_tickets.csv` | 12,000 exported tickets, about 112 days of coverage, and zero missing resolution timestamps for closed tickets |
| `weekly_volume.csv` and `weekly_volume.png` | 16 weeks totaling 12,000 tickets, with weekly counts rising from 600 to 900 |
| `category_counts.csv` and `category_counts.png` | Five categories in descending order, led by dispatch app with 2,449 tickets |
| `resolution_by_category.csv` and `resolution_distribution.png` | Median and 90th-percentile resolution times by category, plus a chart of closed-ticket resolution times |
| `statistical_check.md` | Mann–Whitney U = 5,140,907.5, p < 0.001, and an interpretation of the synthetic results |

## Troubleshoot a failed run

- **PostgreSQL is unready or in recovery.** Check `kubectl get pods -l app=db` and `kubectl logs deployment/db --timestamps`. Rerun the readiness and SQL checks before retrying the pipeline. Preserve the `db-data` persistent volume while investigating.
- **Python cannot import a package.** Repeat the dependency installation with `~/data-science-venv/bin/python` so the packages go into the environment used by the pipeline.
- **An output is missing.** Read the first error from the pipeline run. `run_pipeline.sh` starts the analysis only after data preparation succeeds. Once the error is fixed, rerun the script and check that the output timestamps are current.

## Rebuild on a fresh VM

1. Create a separate Ubuntu VM in VirtualBox. Keep the original VM available. If both VMs run at the same time, assign the new VM a different host port for SSH forwarding.
2. Clone the repository on the new VM. Follow the [Week 7 rebuild instructions](../../week-7/README.md) for k3s, OpenTofu, Helm, GitHub CLI authentication, and deployment. Recreate the local `week-5/terraform.tfvars` from the example using lab credentials. Keep the credential file out of Git.
3. Build and import the web image tagged `week-4-web:v2`, as required by the current deployment. Run `./week-7/deploy.sh` from the repo root, then follow the [Week 8 instructions](../../week-8/README.md) for the VM-side configuration and the [Week 9 instructions](../../week-9/README.md) for backups.
4. Verify that the database and web deployments are ready and that `/health` returns `{"status":"ok"}`.

   ```bash
   kubectl rollout status deployment/db --timeout=120s &&
   kubectl rollout status deployment/web --timeout=120s &&
   curl -fsS "http://$(kubectl get svc web -o jsonpath='{.spec.clusterIP}'):8080/health"
   ```

5. Install the Python dependencies and run the pipeline using the steps above. The generator recreates the synthetic capstone dataset on the fresh database. Compare the new quality report and analysis results with the expected results in this runbook.
6. Record the actual rebuild outcome and any failed or missing steps in `REBUILD-GAPS.md`. For each gap, include the command, what happened, the fix, and the retest result.