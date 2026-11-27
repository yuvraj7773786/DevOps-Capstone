# End-to-End DevOps Automation Platform

**Student:** Yuvraj Singh  
**Roll No.:** 2301010178  
**Project:** DevOps Task API  
**Application:** Python Flask REST API  

## Executive summary
This solution designs and implements a reproducible delivery platform that moves a code change from source control through automated validation, security gates, immutable container packaging, registry publication, Kubernetes deployment, monitoring, and recovery. The sample application is a small Task API so the delivery platform—not application complexity—is the focus. The reference repository supplied by the student demonstrates Git/Jenkins basics and local copy-and-run deployment; this expanded implementation adds container build, vulnerability and dependency checks, SBOM, Helm/Kubernetes, infrastructure automation, observability, and recovery design.

## 1. Goals and requirements
- Traceable source history and peer-reviewed changes.
- Repeatable CI with build/test/security gates.
- Immutable image tags tied to commit SHA.
- Automated deployment with health checks, readiness gates and rollout status.
- Infrastructure declared as code, configuration automation, and Kubernetes orchestration.
- Metrics, dashboards, centralized logs, alerting and operational runbooks.
- Rollback and data recovery paths.
- Least privilege, non-root containers, secret separation and supply-chain controls.

## 2. Chosen application
DevOps Task API: REST endpoints for creating, listing, completing and deleting tasks. Flask, Python 3.12, Gunicorn and SQLite for a compact demonstration. API endpoints: GET `/`, GET `/health`, GET `/ready`, GET `/tasks`, POST `/tasks`, PATCH `/tasks/{id}`, DELETE `/tasks/{id}`, GET `/metrics`. The production recommendation is PostgreSQL; SQLite is retained in the sample to keep setup straightforward.

## 3. Architecture
Developer → GitHub branch/PR → Jenkins webhook/SCM → checkout → unit tests → static analysis/dependency audit → Docker build → Trivy scan → SBOM generation → registry push → Helm release → Kubernetes rolling deployment → smoke test. Prometheus scrapes metrics, Grafana visualizes, Loki/Alloy collects logs, Alertmanager notifies responders. Terraform provisions EKS networking/cluster/node groups; Ansible prepares Jenkins agents.

## 4. Git workflow
Use `main` as protected production branch and short-lived feature branches. Require a PR, one reviewer, passing CI, and no high/critical unresolved scan findings. Commit conventional messages (`feat:`, `fix:`, `docs:`, `test:`). Release image tag is the short Git SHA; never deploy `latest` in production. Jenkins records the full commit SHA and deployment history.

Commands: `git switch -c feat/task-validation`; edit; `git add`; `git commit -m 'feat: validate task titles'`; `git push -u origin feat/task-validation`; open PR; merge only after checks.

## 5. CI/CD pipeline stages
1. Checkout source and identify commit SHA.
2. Install locked dependencies in isolated environment.
3. Run unit/integration tests; publish JUnit reports.
4. Run Bandit static analysis and pip-audit dependency scan.
5. Build Docker image with commit metadata.
6. Trivy scan image; fail on HIGH/CRITICAL.
7. Generate CycloneDX SBOM with Syft and archive artifact.
8. Authenticate using short-lived or scoped registry credentials; push immutable tag.
9. Deploy via Helm to Kubernetes.
10. Wait for rollout and execute smoke tests. Failure blocks promotion and invokes rollback procedure.

Jenkinsfile is included in the project bundle. Configure agent tools and credentials before use; the pipeline is a template and has not been run against a live Jenkins, registry, or cluster in this report.

## 6. Containerization
Dockerfile uses python:3.12-slim, installs runtime dependencies, adds a non-root user, exposes port 5000, and runs Gunicorn. It avoids privileged runtime, separates build from runtime concerns, and uses `.dockerignore` to keep Git metadata, virtual environments and secrets out of the image. For production, pin the base image by digest and use a multi-stage build if compiled dependencies are introduced.

## 7. Kubernetes and deployment strategy
Helm chart deploys a Deployment with two replicas, RollingUpdate (`maxSurge: 1`, `maxUnavailable: 0`), ClusterIP Service, PVC, CPU-based HPA, readiness/liveness probes, non-root security context, read-only root filesystem, dropped Linux capabilities and ingress-restricted NetworkPolicy. A real cluster needs ingress/TLS, storage class and network-policy enforcement configured.

**Advanced strategy: canary promotion.** For riskier releases, deploy a canary version at 5% traffic for 10–15 minutes; compare error rate, p95 latency and resource saturation to baseline. If SLOs hold, progressively increase to 25%, 50%, then 100%. If thresholds breach, stop promotion and route traffic back to stable. The included Helm release demonstrates rolling deployment; canary traffic splitting requires a service mesh or ingress controller configured with weighted routing (e.g., Istio/Argo Rollouts) and is a documented production extension, not falsely claimed as already active.

## 8. Infrastructure automation
Terraform folder uses the AWS EKS module to declare cluster and managed node group. Variables require region, VPC and private subnets. Recommended plan/apply flow: `terraform fmt -check`; `terraform init`; `terraform validate`; `terraform plan -out=tfplan`; peer-review plan; `terraform apply tfplan`. Use remote state with encryption, locking, restricted access and separate environments. Never commit state or credentials. Ansible playbook installs Git, Python, Docker and creates an agent workspace on Ubuntu build agents. Terraform provisions infrastructure; Ansible configures hosts—avoid using both to manage the same resource.

## 9. Security controls
- Branch protection and pull-request reviews; Jenkins credentials stored in credential store.
- Secrets injected at runtime from secret manager; no `.env`, tokens, private keys or passwords in Git/image/log.
- SAST (Bandit), dependency audit (pip-audit), container scan (Trivy), SBOM (Syft/CycloneDX).
- Non-root container, minimal image, read-only filesystem, dropped capabilities, no privilege escalation.
- Kubernetes RBAC least privilege; network policies; TLS at ingress; encrypt secrets at rest and restrict access.
- Image provenance/signing (production extension: Cosign), admission policy (Kyverno/OPA), periodic patching and audit logging.
- Scan exceptions are time-bound, reviewed, documented and never silently ignored.

## 10. Observability
Metrics endpoint `/metrics` exposes request counters and latency histogram. Prometheus scrapes it; Grafana dashboard tracks throughput, error rate, latency percentiles, CPU/memory, restarts and replica availability. Loki with Promtail or Grafana Alloy centralizes stdout/stderr logs. Logs must be structured and contain request IDs but no credentials or sensitive user data.

Suggested alerts: HTTP 5xx ratio > 5% for 5 min; p95 latency > 1s for 10 min; restarts > 3 in 15 min; node disk > 85%; desired vs available replicas mismatch for 5 min. Alertmanager routes notifications with runbook links and escalation owner.

## 11. Recoverability and rollback
- Application rollback: `helm rollback devops-app REVISION -n production`; verify `kubectl rollout status` and smoke tests.
- Kubernetes rollback: `kubectl rollout undo deployment/devops-app -n production` (when deployment history is retained).
- Pipeline rollback: redeploy last known-good immutable image tag; never rebuild an old commit with a mutable tag.
- Data recovery: schedule automated encrypted PostgreSQL backups, point-in-time recovery, retention policy and quarterly restore tests. PVC snapshots are supplementary, not the sole backup.
- Disaster recovery: infrastructure as code rebuild in secondary region/account; documented RTO/RPO, DNS failover and restore runbook. Test the process in staging.
- Incident sequence: alert → triage dashboard/logs → stop rollout → rollback → verify SLO → preserve evidence → postmortem/action items.

## 12. Test plan and acceptance criteria
| Area | Test | Acceptance |
|---|---|---|
| API | Health/readiness | 200 response; readiness DB query works |
| CRUD | Create/list/update/delete | Expected status codes and task state |
| Validation | Empty title / invalid done field | 400, no malformed data persisted |
| CI | Test failure | Pipeline fails and image is not promoted |
| Security | High/critical image finding | Scan gate blocks push/deploy |
| Kubernetes | Readiness failure | Service does not route to unready pod |
| Deployment | New image rollout | All replicas ready; smoke test passes |
| Recovery | Rollback previous tag | Service returns to previous healthy version |
| Monitoring | Inject 5xx/latency | Alert fires within configured window |
| Backup | Restore drill | Data restored and integrity checked |

## 13. Implementation and reproducibility
Project bundle contains app, tests, Dockerfile, Jenkinsfile, Helm chart, Terraform files, Ansible playbook and observability notes. Run locally with Python virtualenv; test with pytest; build image; deploy chart after a cluster is configured. Detailed commands are in README. Validate before claiming production readiness: live CI execution, scan output, cluster deployment, dashboards, alerts, backup and restore tests must be captured from the real environment.

## 14. Limitations and production upgrades
The sample stores data in SQLite on a single PVC, which is not safe for horizontally scaled multi-replica production use. Replace it with PostgreSQL and migration tooling; configure ingress/TLS, cloud secret manager, storage class, autoscaler, registry, Jenkins agent, cluster access and weighted canary routing. Infrastructure files are an adaptable blueprint, not an applied cloud environment. The report distinguishes design and source implementation from live evidence.

## 15. Conclusion
This platform automates the delivery path and establishes quality/security gates, container packaging, Kubernetes rollout, infrastructure/configuration automation, observability and recovery practices. The included code is a reproducible starting point. Production readiness is achieved only after environment-specific configuration, live execution, security review, operational ownership, and restore/rollback drills.

## References
- GitHub Actions/Jenkins Pipeline concepts: https://www.jenkins.io/doc/book/pipeline/
- Docker build best practices: https://docs.docker.com/build/building/best-practices/
- Kubernetes Deployments: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- Kubernetes probes: https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/
- Helm: https://helm.sh/docs/
- Terraform: https://developer.hashicorp.com/terraform/docs
- Ansible: https://docs.ansible.com/
- Prometheus: https://prometheus.io/docs/introduction/overview/
- Grafana Loki: https://grafana.com/docs/loki/latest/
- Trivy: https://aquasecurity.github.io/trivy/
- Syft SBOM: https://github.com/anchore/syft


## Command-Based Practical Evidence (Screenshot Replacement)

The practical evidence section is written as terminal commands and verification steps rather than screenshots. Commands for Git, local application tests, Docker, security scans, Helm/Kubernetes, scaling, monitoring, rollback, Terraform, Ansible, and blue-green release verification are provided in `docs_COMMAND_EVIDENCE.md`. These are execution instructions, not fabricated command outputs. Run them in your environment to obtain real evidence if required.
