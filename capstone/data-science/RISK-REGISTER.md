# Harborlight Logistics risk register

Otto Ganser · INET 4031 Applied Data Science

Likelihood and impact are estimated as Low, Medium, or High for this single-VM course environment. The residual ratings assume the listed controls remain in place. The ratings are judgments based on observed failures and the remaining exposure.

| ID | Risk and consequence | Before likelihood / impact | Mitigation | After likelihood / impact | Verification or remaining exposure |
|---|---|---|---|---|---|
| R01 | Fresh database volume permissions block initialization and prevent deployment. | High / High | Verify the new volume path and align its ownership with PostgreSQL UID/GID 999. Document the conditional fix. | Low / High | Initialization passed after the ownership change. Repeat the check on a newly provisioned volume. [Rebuild log](REBUILD-GAPS.md) |
| R02 | AppArmor signal denials block database startup or recovery. | High / High | Upgrade to the tested k3s build with the containerd fix and reboot with AppArmor enabled. | Low / High | Rollout and SQL passed on the rebuilt VM. Future runtime updates require a retest. [Rebuild log](REBUILD-GAPS.md) |
| R03 | A failed deploy leaves a tainted resource and a replacement plan. | Medium / High | Use the deploy guard. Clear the taint only after confirming the exact resource is healthy. | Low / High | The follow-up apply reported zero resources destroyed. [Rebuild log](REBUILD-GAPS.md) |
| R04 | Limited root filesystem space blocks image pulls or builds. | High / Medium | Check disk space before setup and expand the root filesystem where verified LVM space is available. | Low / Medium | Available space rose from 5.1 GB to 13 GB. Images and backups can still grow. [Rebuild log](REBUILD-GAPS.md) |
| R05 | A leaked credential or unintended pod access exposes the database. | Medium / High | Ignore local credentials and state, restrict local file access, use Secret references, and restrict DB ingress. | Low / High | Controls are configured. An unauthorized connectivity test is outside this record. [Control matrix](CONTROL-MATRIX.md) |
| R06 | VM loss or data deletion makes the application database unavailable. | Medium / High | Schedule backups, retain an off-VM copy, and test restoration on a fresh VM. | Low / High | A saved dump restored 12,000 capstone tickets and one app ticket. Recovery depends on the age and availability of the copy. [Rebuild log](REBUILD-GAPS.md) |
| R07 | Missing categories, duplicate rows, or bad timestamps distort analysis. | Medium / High | Validate the export and compare analysis totals with the quality report. | Low / High | The QA run matched 12,000 total and 11,982 closed. [QA report](../../docs/qa-report-final.md) |
| R08 | Synthetic arrivals or assumed handling times lead to incorrect staffing decisions. | High / High | State the data is synthetic, distinguish active work from elapsed resolution, and model 20% growth. Verify assumptions with real desk records before acting. | Medium / High | Assumptions and limits are documented. Real workload validation remains open. [Staffing report](report.md) |
