# Capstone Architecture

The Harborlight Logistics capstone runs on one Ubuntu VirtualBox VM. The VM hosts a single-node k3s cluster with the Flask application, PostgreSQL, and Prometheus. The capstone scripts run on the VM host.

```mermaid
flowchart TD
    subgraph VM["Ubuntu VirtualBox VM"]
        Run["run_pipeline.sh"]
        Prepare["prepare_data.py"]
        Analyze["analyze.py"]
        Export["Ticket export and data quality CSV"]
        Results["Summary CSVs, charts and statistical check"]

        subgraph Cluster["k3s cluster"]
            Web["Flask web deployment"]
            DB["PostgreSQL deployment"]
            Volume["db-data persistent volume"]
            Metrics["PostgreSQL exporter"]
            Prom["Prometheus"]

            Web -->|"Reads and writes tickets"| DB
            DB -->|"Persists database files"| Volume
            Metrics -->|"Reads database metrics"| DB
            Prom -->|"Scrapes metrics"| Metrics
        end

        Run -->|"1. Prepare data"| Prepare
        Run -->|"2. Run analysis after QA passes"| Analyze
        Prepare -->|"Loads and exports capstone_tickets"| DB
        Prepare --> Export
        Export --> Analyze
        Analyze --> Results
    end
```

Flask uses `public.tickets` for the application. The capstone uses `public.capstone_tickets` for the synthetic dataset. The preparation script uses `kubectl exec` and `psql` to load and export the synthetic rows. Python reads the resulting CSV to calculate weekly volume, category counts, resolution times, and peak-hour arrivals for the staffing estimate.

OpenTofu manages the application and database resources. The Week 7 deployment script also deploys Prometheus through Helm. Prometheus supports the environment checkpoint.