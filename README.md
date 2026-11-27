# End-to-End DevOps Automation Platform — Yuvraj Singh

Student: Yuvraj Singh | Roll No: 2301010178

A reference implementation for a Task REST API delivered through Git → Jenkins CI/CD → Docker → Kubernetes/Helm with Terraform, Ansible, security scanning, monitoring/logging and rollback guidance.

## Architecture
Developer → GitHub PR/main → Jenkins → tests + Bandit + pip-audit → Docker build → Trivy scan + Syft SBOM → registry → Helm deploy → Kubernetes (rolling update + HPA) → Prometheus/Grafana/Loki.

## Local quick start
```bash
cd devops_platform
python3 -m venv .venv
. .venv/bin/activate
pip install -r app/requirements.txt
pip install gunicorn
export DB_PATH="$PWD/tasks.db"
flask --app app run --host 127.0.0.1 --port 5000
```
Test in another terminal:
```bash
python -m pytest -q
curl http://127.0.0.1:5000/health
curl -X POST http://127.0.0.1:5000/tasks -H 'Content-Type: application/json' -d '{"title":"first task"}'
```

## Build container
```bash
docker build -t devops-task-api:local .
docker run --rm -p 5000:5000 -v taskdata:/data devops-task-api:local
```

## Kubernetes deploy (cluster/context must already exist)
```bash
helm upgrade --install devops-app ./helm/devops-app -n production --create-namespace \
  --set image.repository=ghcr.io/OWNER/devops-task-api --set image.tag=VERSION
kubectl rollout status deploy/devops-app -n production
kubectl get pods,svc,hpa,pvc -n production
```

Replace OWNER and VERSION. The Jenkinsfile expects configured Jenkins tools, Docker daemon access, credentials `registry-creds`, environment variables `REGISTRY` and `IMAGE_NAME`, Helm, kubectl, Trivy and Syft on the agent. Secrets must be Jenkins credentials or a secret manager, never committed.

## Important design caveat
SQLite on a single PVC is suitable only for a small demonstration. For production with multiple replicas, migrate to managed PostgreSQL, add migrations, backups/PITR and connection pooling. A real production cluster also needs a configured ingress, TLS certificate, secret manager, storage class, DNS, and AWS IAM permissions. Terraform is a configurable EKS module blueprint and requires an existing VPC/subnet IDs; it is not a turnkey free deployment.

## Jenkins agent prerequisites and variables
Install/configure Python 3, Docker CLI/daemon, Helm, kubectl, Trivy, Syft, and Git on the Jenkins agent. Configure Jenkins environment variables `REGISTRY` (e.g., registry hostname) and `IMAGE_NAME` (repository path), plus credentials ID `registry-creds` for push. Add kubeconfig or cloud auth through a short-lived, least-privilege Jenkins credential; avoid static admin credentials. The Jenkins pipeline references these prerequisites and should be validated with a test namespace before production.


## Command-based evidence (screenshots section replacement)

Run the practical verification commands in [docs_COMMAND_EVIDENCE.md](docs_COMMAND_EVIDENCE.md). This section provides terminal commands and checks instead of screenshots. Command outputs are not fabricated.
