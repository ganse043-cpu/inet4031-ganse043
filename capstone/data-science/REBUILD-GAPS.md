# Fresh VM Rebuild Gap Log

**Rebuild status:** Passed on `inet4031rebuild` on December 11, 2026, after applying the fixes below.

| Rebuild check | Actual result |
|---|---|
| Clone and deploy | The k3s node was Ready. OpenTofu deployed PostgreSQL, Flask, and the database exporter. Helm installed Prometheus. |
| Database and web | PostgreSQL answered a query against `incidents` and reported `pg_is_in_recovery() = f`. The web rollout passed and `/health` returned `{"status":"ok"}`. |
| Backup restore | Restored `db-20261211-190001.dump` and verified 12,000 capstone tickets and 1 application ticket. |
| Scheduled jobs | Verified that cron was active and listed both the two-minute deploy job and the five-minute backup job. |
| Capstone proof of life | `bash capstone/data-science/run_pipeline.sh` passed QA and regenerated all analysis outputs. Counts matched `data_quality.csv` with 12,000 total tickets and 11,982 closed. |

## Gaps and fixes

| Gap | Fix | Retest result |
|---|---|---|
| The root filesystem had only 5.1 GB free after Ubuntu installation. | Used `sudo vgs` to find 9.11 GiB of unallocated space, then extended the root logical volume and filesystem. | `df -h /` showed a 19 GB root filesystem with 13 GB free after resizing. |
| PostgreSQL could not initialize the fresh `db-data` volume. The host directory was owned by `root:root`, and `initdb` failed with `Operation not permitted`. | Looked up the directory from the bound persistent volume, set its owner to `999:999`, and set its mode to `700`. | `initdb` completed and created the database. A separate AppArmor error still blocked startup. |
| On kernel `7.0.0-48-generic`, AppArmor denied signals from PostgreSQL processes, and the database rollout timed out. | Upgraded the rebuild VM from k3s `v1.37.3+k3s1` to the `v1.37.4-rc2+k3s1` release candidate, which bundled containerd `2.3.8-k3s1`, then rebooted. | The database rolled out and answered SQL queries. |
| The first failed rollout left `kubernetes_deployment_v1.db` tainted in OpenTofu state. | Verified PostgreSQL was healthy, cleared the taint for that Deployment, and reran `./week-7/deploy.sh`. | OpenTofu added the two remaining Deployments with zero resources destroyed. Prometheus installed and the web health check passed. |