# Observability deployment notes

Deploy Prometheus Operator / kube-prometheus-stack and Grafana with Helm in a monitoring namespace. Configure Prometheus to scrape `/metrics` on port 5000 (annotations are present on pods). Import a dashboard showing request rate, error rate, latency histogram, pod CPU/memory, restarts, and deployment replicas.

Deploy Loki and Promtail (or Grafana Alloy) for cluster and application logs. Container logs are emitted to stdout/stderr; avoid logging secrets, authorization headers, or personal data. Add alert rules: API error rate > 5% for 5 minutes, p95 latency > 1 second for 10 minutes, pod restart count > 3 in 15 minutes, node disk > 85%, and deployment unavailable replicas > 0 for 5 minutes. Route alerts to email/Slack through Alertmanager with an on-call owner and runbook.
