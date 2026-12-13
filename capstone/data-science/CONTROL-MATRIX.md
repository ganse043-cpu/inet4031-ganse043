# Harborlight Logistics control matrix

Otto Ganser · INET 4031 Applied Data Science

The matrix covers the synthetic ticket pipeline, its Kubernetes deployment, and the staffing report. “Configured” means repository evidence establishes the intended control. “Verified” means the linked records document an observed result.

| ID | Control | Verification and evidence | Status |
|---|---|---|---|
| C01 | Keep database variables and OpenTofu state out of Git. | Check ignore rules and local variable-file permissions. See [ignore rules](../../.gitignore) and [runbook](RUNBOOK.md). | Configured |
| C02 | Inject database credentials through Kubernetes Secrets. | Review workload secret references in [database configuration](../../week-5/db.tf) and [web configuration](../../week-5/web.tf). | Configured |
| C03 | Run PostgreSQL as non-root UID/GID 999. | Compare the [deployment configuration](../../week-5/db.tf) with the live security settings collected by the evidence script. | Configured |
| C04 | Prevent privilege escalation in workload containers. | Review the deployment security contexts and Checkov checks in the [deploy gate](../../.github/workflows/deploy-gate.yml). | Configured |
| C05 | Limit inbound PostgreSQL traffic to web and exporter pods on TCP 5432. | Inspect the [network policy](../../week-5/network.tf) and deployed rule. Connectivity from an unauthorized pod was not tested in this record. | Configured |
| C06 | Check infrastructure formatting and validity and render the monitoring chart in CI. | Review OpenTofu and Helm jobs in the [deploy gate](../../.github/workflows/deploy-gate.yml). | Configured |
| C07 | Scan infrastructure configuration for privileged containers and missing resource requests or limits. | Review the Checkov policy list in the [deploy gate](../../.github/workflows/deploy-gate.yml). | Configured |
| C08 | Block automated deploy plans that destroy or replace resources. | Inspect the [deploy script](../../week-7/deploy.sh) and the blocked replacement in the [rebuild log](REBUILD-GAPS.md). | Verified |
| C09 | Require a ready database and a healthy Flask endpoint after deployment. | Check the SQL and web health results in the [rebuild log](REBUILD-GAPS.md). | Verified |
| C10 | Back up PostgreSQL and verify that a dump can be restored. | Review the [backup procedure](../../week-9/README.md) and restored row counts in the [rebuild log](REBUILD-GAPS.md). | Verified restore |
| C11 | Keep generated data separate from application tickets. | Review [data design](DATA.md) and the separate table counts in the [rebuild log](REBUILD-GAPS.md). | Verified |
| C12 | Enforce minimum ticket volume and date coverage. | Review row count and coverage in [data quality output](output/data_quality.csv). | Verified |
| C13 | Validate every category and closed-ticket resolution timestamp. | Review category and timestamp checks in [data quality output](output/data_quality.csv). | Verified |
| C14 | Detect duplicate ticket IDs and verify repeatable exports. | Review the duplicate count and SHA-256 comparison in the [QA report](../../docs/qa-report-final.md). | Verified |
| C15 | Reconcile analysis totals against the quality report. | Compare counts and regenerate outputs using the [analysis script](analyze.py) and [QA report](../../docs/qa-report-final.md). | Verified |
| C16 | State synthetic-data limits and staffing assumptions. | Review the active handling time, availability, and 20% growth scenario in the [staffing report](report.md). | Documented |

Run `bash capstone/data-science/collect_evidence.sh` on the deployed VM to collect a dated record of live checks. The script records the commit and context alongside each command result. A successful collection does not establish controls outside the checks performed.
