# Capstone Data Science Runbook

This runbook covers how to run, verify, and rebuild the Harborlight Logistics ticket analysis on an Ubuntu VM. Run commands from the repository root unless a step says otherwise.

## Run the pipeline

1. Confirm PostgreSQL is ready and out of recovery.

   ```bash
   kubectl rollout status deployment/db --timeout=120s &&
   ./week-10/sql.sh "SELECT pg_is_in_recovery();"
   ```

   The rollout should succeed and the SQL query should return `f`.

2. Create the Python virtual environment and install the dependencies.

   ```bash
   sudo apt install python3-venv &&
   python3 -m venv ~/data-science-venv &&
   ~/data-science-venv/bin/python -m pip install \
     -r capstone/data-science/requirements.txt
   ```

3. If the VM contains application data, make a Week 9 backup before running the pipeline. Confirm the backup succeeds.

   ```bash
   ./week-9/backup.sh
   ```

4. Run the full pipeline.

   ```bash
   bash capstone/data-science/run_pipeline.sh
   ```

   The script reloads the synthetic rows into `public.capstone_tickets`, exports and validates them, and runs the analysis. The Flask application uses its own `public.tickets` table.

## Verify the results

A successful run prints `QA passed` and `Row counts match data_quality.csv: 12,000 total tickets, 11,982 closed.` The `relation "capstone_tickets" already exists, skipping` notice is expected on repeat runs.

```bash
ls -lt capstone/data-science/output/
cat capstone/data-science/output/data_quality.csv
```

| Output | What to verify |
|---|---|
| `data_quality.csv` and `capstone_tickets.csv` | 12,000 exported tickets, about 112 days of coverage, and zero missing resolution timestamps for closed tickets |
| `weekly_volume.csv` and `weekly_volume.png` | 16 weeks totaling 12,000 tickets, with weekly counts rising from 600 to 900 |
| `category_counts.csv` and `category_counts.png` | Five categories in descending order, led by dispatch app with 2,449 tickets |
| `resolution_by_category.csv` and `resolution_distribution.png` | Median and 90th-percentile resolution times by category, plus a histogram of closed-ticket resolution times |
| `statistical_check.md` | Mann–Whitney U = 5,140,907.5, p < 0.001, with an interpretation of the synthetic results |

The staffing calculation should report 3,480 tickets in the four-week window and an average of 14.55 arrivals during the busiest weekday hour, 11:00–12:00 UTC.

## Troubleshoot a failed run

- **PostgreSQL is unready or in recovery.** Check `kubectl get pods -l app=db` and `kubectl logs deployment/db --timestamps`. Preserve the `db-data` claim while investigating. Use the troubleshooting steps below if the logs match a fresh-VM failure.
- **Python cannot import a package.** Install the dependencies using `~/data-science-venv/bin/python -m pip` so they go into the environment used by the pipeline.
- **An output is missing.** Read the first error from the pipeline run. `run_pipeline.sh` starts the analysis only after data preparation succeeds. Once the error is fixed, rerun the script and check the output timestamps.

## Rebuild on a fresh VM

1. Create a separate Ubuntu Server ARM64 VM in VirtualBox and keep the original VM available. Use NAT port forwarding for SSH. The original VM uses Mac port `2222`, and the rebuild VM uses Mac port `2223` forwarded to guest port `22`. To connect from the Mac:

   ```bash
   ssh -p 2223 oganser@127.0.0.1
   ```

2. On the rebuild VM, install Docker, Git, and GitHub CLI. Sign in with `gh auth login`, then clone the repository:

   ```bash
   git clone --branch master https://github.com/ganse043-cpu/inet4031-ganse043.git
   cd inet4031-ganse043
   ```

   Check `df -h /` before pulling images. If it shows less than 10 GB free, check the LVM allocation using the disk troubleshooting steps below.

3. Follow the [Week 7 rebuild instructions](../../week-7/README.md) for k3s, OpenTofu, and Helm. Confirm that `kubectl get nodes` shows the new node as `Ready`. Copy `week-5/terraform.tfvars.example` to `week-5/terraform.tfvars`, fill in the local credentials, and set permissions to `600`. Keep the credentials out of Git.

4. Build and import the web image, then deploy the stack. The deploy script also installs Prometheus.

   ```bash
   sudo docker build -t week-4-web:v2 week-4/app &&
   sudo docker save -o /tmp/week-4-web-v2.tar week-4-web:v2 &&
   sudo k3s ctr images import /tmp/week-4-web-v2.tar &&
   ./week-7/deploy.sh
   ```

5. Verify the database, the web rollout, and the health endpoint.

   ```bash
   kubectl rollout status deployment/db --timeout=120s &&
   ./week-10/sql.sh "SELECT current_database(), pg_is_in_recovery();" &&
   kubectl rollout status deployment/web --timeout=120s &&
   curl -fsS "http://$(kubectl get svc web -o jsonpath='{.spec.clusterIP}'):8080/health"
   ```

   On the rebuild VM, the SQL query returned `incidents` and `f`. The health endpoint returned `{"status":"ok"}`.

6. Follow [Week 8](../../week-8/README.md) for VM-side file permissions and [Week 9](../../week-9/README.md) for the backup restore. Create the backup directory on the rebuild VM:

   ```bash
   mkdir -p -m 700 ~/backups
   ```

   From **Mac Terminal**, copy the backup from the original VM to the Mac, then from the Mac to the rebuild VM. These commands use the backup verified on December 11. Substitute the actual filename for a different backup.

   ```bash
   scp -P 2222 oganser@127.0.0.1:backups/db-20261211-190001.dump ~/Downloads/ &&
   scp -P 2223 ~/Downloads/db-20261211-190001.dump oganser@127.0.0.1:backups/
   ```

   Back on the **rebuild VM**, restore and verify:

   ```bash
   ./week-9/restore.sh "$HOME/backups/db-20261211-190001.dump" &&
   ./week-9/sql.sh
   ```

   The December 11 backup restored 12,000 capstone tickets and 1 application ticket.

7. Restore the two-minute deploy schedule and five-minute backup schedule. First run `crontab -l`. If neither job is listed, run this once from the repository root. If one job already exists, use `crontab -e` to add only the missing entry.

   ```bash
   (
     crontab -l 2>/dev/null
     echo "*/2 * * * * $PWD/week-7/deploy.sh >> $HOME/deploy.log 2>&1"
     echo "*/5 * * * * $PWD/week-9/backup.sh >> $HOME/backup.log 2>&1"
   ) | crontab -

   crontab -l
   systemctl is-active cron
   ```

8. Install the Python dependencies and run the one-command pipeline using the steps above. Verify the counts and regenerated outputs. Record the outcome and any gaps in [REBUILD-GAPS.md](REBUILD-GAPS.md).

### Fresh VM troubleshooting

The following fixes were tested on `inet4031rebuild` on December 11, 2026. Use the step that matches the problem you see.

#### Root filesystem has less than 10 GB free

```bash
df -h /
sudo vgs
```

On the rebuild VM, `/` had 5.1 GB free and `ubuntu-vg` had 9.11 GiB of unallocated space. If `/` is on `/dev/ubuntu-vg/ubuntu-lv` and the volume group has free space, extend the logical volume and filesystem:

```bash
sudo lvextend -r -l +100%FREE /dev/ubuntu-vg/ubuntu-lv &&
df -h /
```

After the resize, `/` was 19 GB with 13 GB free.

#### PostgreSQL cannot initialize the fresh data volume

If `db-data` is `Bound` and PostgreSQL logs `initdb: error: could not change permissions` for `/var/lib/postgresql/data`, look up the host directory and check its owner:

```bash
pv=$(kubectl get pvc db-data -o jsonpath='{.spec.volumeName}')
db_dir=$(kubectl get pv "$pv" -o jsonpath='{.spec.hostPath.path}{.spec.local.path}')
printf 'Database volume path: %s\n' "$db_dir"
test -n "$db_dir" && sudo stat -c '%u:%g %a %n' -- "$db_dir"
```

On the rebuild VM, the fresh directory was owned by `root:root`, and the database container ran as UID and GID `999`. After confirming those conditions and that the path belongs to the **fresh `db-data` volume**, run these commands in the same terminal:

```bash
test -n "$db_dir" &&
sudo chown 999:999 -- "$db_dir" &&
sudo chmod 700 -- "$db_dir"
```

Keep the claim in place. The database pod will retry startup. On the rebuild VM, `initdb` completed after the ownership change.

#### AppArmor denies PostgreSQL signals

If PostgreSQL logs `could not signal for checkpoint: Permission denied`, check the kernel log:

```bash
sudo journalctl -k -b --no-pager |
  grep -E 'apparmor="DENIED".*operation="signal".*comm="postgres"' |
  tail -n 10
```

The rebuild VM logged these denials on kernel `7.0.0-48-generic` with k3s `v1.37.3+k3s1` and containerd `2.3.7-k3s1`. The tested fix was to upgrade k3s to the `v1.37.4-rc2+k3s1` release candidate, which bundled containerd `2.3.8-k3s1`, then reboot the rebuild VM.

```bash
curl -fsSL https://get.k3s.io -o /tmp/install-k3s.sh &&
sudo env INSTALL_K3S_VERSION='v1.37.4-rc2+k3s1' sh /tmp/install-k3s.sh &&
sudo reboot
```

Reconnect on port `2223`. Confirm the containerd server version, then verify PostgreSQL:

```bash
cd ~/inet4031-ganse043
sudo k3s ctr version
kubectl rollout status deployment/db --timeout=45s &&
./week-10/sql.sh "SELECT current_database(), pg_is_in_recovery();"
```

The database rollout passed after reboot, and the query returned `incidents` and `f`.

#### OpenTofu plans to replace a tainted database Deployment

The first rollout timeout left `kubernetes_deployment_v1.db` tainted in OpenTofu state. Clear the taint only if the plan names that Deployment as tainted, the database rollout has since passed, and the SQL query confirms PostgreSQL is out of recovery.

From the repository root:

```bash
tofu -chdir=week-5 untaint kubernetes_deployment_v1.db &&
./week-7/deploy.sh
```

On the rebuild VM, the next plan added the web and database-exporter Deployments with zero resources destroyed. The deploy script installed Prometheus, and the web health check passed.