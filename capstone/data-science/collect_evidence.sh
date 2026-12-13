#!/usr/bin/env bash
# Collect read-only evidence from the deployed VM.
set -uo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd) || exit 1
cd "$root" || exit 1
export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/config}"
umask 077

log=$(mktemp "${TMPDIR:-/tmp}/harborlight-evidence-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX") || exit 1
failures=0

record() {
  local label=$1 status
  shift
  printf '\n## %s\n' "$label"
  if "$@"; then
    printf 'Result: OK\n'
  else
    status=$?
    printf 'Result: FAILED (exit %s)\n' "$status"
    failures=$((failures + 1))
  fi
}

check_health() {
  local ip
  ip=$(kubectl get svc web --request-timeout=10s -o jsonpath='{.spec.clusterIP}') || return
  [[ -n "$ip" && "$ip" != None ]] || return 1
  curl -fsS --max-time 10 "http://$ip:8080/health" || return
  printf '\n'
}

check_counts() {
  local live_counts
  live_counts=$(timeout 30 ./week-10/sql.sh) || return
  printf '%s\n' "$live_counts"
  python3 - "$live_counts" <<'PY'
import csv
import sys
from pathlib import Path

output = Path("capstone/data-science/output")
with (output / "data_quality.csv").open(newline="") as file:
    quality = {row["check"]: row for row in csv.DictReader(file)}
expected = int(quality["row_count"]["measured_value"])
closed = int(quality["closed_ticket_count"]["measured_value"])
failures = [name for name, row in quality.items() if row["result"] == "fail"]

live = dict(line.split(": ", 1) for line in sys.argv[1].splitlines() if ": " in line)
if live.get("capstone_tickets") != str(expected):
    failures.append("live capstone_tickets count")
for name in ("weekly_volume.csv", "category_counts.csv"):
    with (output / name).open(newline="") as file:
        total = sum(int(row["incident_count"]) for row in csv.DictReader(file))
    print(f"{name}: {total:,} tickets")
    if total != expected:
        failures.append(name)
print(f"Quality report: {expected:,} tickets, {closed:,} closed")
if failures:
    raise SystemExit("Check failures: " + ", ".join(failures))
PY
}

{
  printf '# Harborlight Logistics evidence\n'
  date -u
  record "Repository commit" git rev-parse HEAD
  record "Kubernetes context" kubectl config current-context
  record "Node readiness" kubectl get nodes --request-timeout=10s
  record "Database rollout" kubectl rollout status deployment/db --timeout=30s
  record "Web rollout" kubectl rollout status deployment/web --timeout=30s
  record "Flask health" check_health
  record "Database network policy" kubectl get networkpolicy db-clients --request-timeout=10s -o yaml
  record "Database container security context" kubectl get deployment db --request-timeout=10s \
    -o 'jsonpath={.spec.template.spec.containers[0].securityContext}{"\n"}'
  record "Credential file ignore rule" git check-ignore week-5/terraform.tfvars
  record "Database and analysis counts" check_counts
  printf '\nChecks with errors: %s\n' "$failures"
} > "$log" 2>&1

printf 'Evidence report: %s\n' "$log"
((failures == 0))
