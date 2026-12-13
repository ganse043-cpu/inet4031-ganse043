## How to run this

The INET 4031 data science capstone uses a PostgreSQL-backed Python pipeline to analyze synthetic Harborlight Logistics support tickets.

On a fresh Ubuntu VirtualBox VM, follow the [fresh VM rebuild instructions](capstone/data-science/RUNBOOK.md#rebuild-on-a-fresh-vm) first. On a VM where the stack is already running, follow the [readiness and backup checks](capstone/data-science/RUNBOOK.md#run-the-pipeline), then install the Python dependencies from the repository root:

```bash
python3 -m venv ~/data-science-venv &&
~/data-science-venv/bin/python -m pip install \
  -r capstone/data-science/requirements.txt
```

Run the full pipeline from the repository root:

```bash
bash capstone/data-science/run_pipeline.sh
```

A successful run prints `QA passed` and confirms that the analysis counts match `data_quality.csv`, with **12,000 total tickets and 11,982 closed**. The CSVs, PNG charts, and statistical check are written to `capstone/data-science/output/`.

See the [staffing report](capstone/data-science/report.md), [architecture](capstone/data-science/ARCHITECTURE.md), and [QA results](docs/qa-report-final.md).

See the [control matrix](capstone/data-science/CONTROL-MATRIX.md) and [risk register](capstone/data-science/RISK-REGISTER.md). To collect read-only evidence on the deployed VM, run `bash capstone/data-science/collect_evidence.sh` from the repository root. The script prints the path to the dated report.
