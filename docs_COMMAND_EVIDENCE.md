# Command-Based Practical Evidence (Screenshot Replacement)

The assignment's screenshots/evidence section is represented by commands and verification checks. Outputs are not fabricated; run these commands to produce actual terminal evidence if requested.


## Git workflow
```bash
git status
git switch -c feature/task-validation
git add .
git commit -m "feat: validate task input"
git push -u origin feature/task-validation
```

## Local application and tests
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt
pytest -v
export DB_PATH="$PWD/tasks.db"
flask --app app run --host 127.0.0.1 --port 5000
curl -i http://127.0.0.1:5000/health
curl -i http://127.0.0.1:5000/ready
curl -X POST http://127.0.0.1:5000/tasks -H 'Content-Type: application/json' -d '{"title":"Prepare release"}'
curl http://127.0.0.1:5000/tasks
```

## Docker
```bash
docker build -t devops-task-api:local .
docker run --rm -p 5000:5000 -v taskdata:/data devops-task-api:local
docker ps
docker logs <container-id>
```

## Jenkins/security pipeline checks
```bash
pytest -q
bandit -r app
pip-audit -r app/requirements.txt
trivy image --severity HIGH,CRITICAL devops-task-api:local
syft devops-task-api:local -o cyclonedx-json > sbom.json
```

## Kubernetes/Helm verification
```bash
helm lint ./helm/devops-app
helm template devops-app ./helm/devops-app
helm upgrade --install devops-app ./helm/devops-app -n production --create-namespace --set image.repository=ghcr.io/OWNER/devops-task-api --set image.tag=VERSION
kubectl get pods,svc,hpa,pvc -n production
kubectl rollout status deployment/devops-app -n production
kubectl describe deployment/devops-app -n production
kubectl logs deployment/devops-app -n production --tail=100
```

## Scaling, monitoring, and recovery
```bash
kubectl scale deployment/devops-app --replicas=3 -n production
kubectl get pods -n production -w
kubectl top pods -n production
kubectl get events -n production --sort-by=.metadata.creationTimestamp
kubectl rollout history deployment/devops-app -n production
kubectl rollout undo deployment/devops-app -n production
kubectl rollout status deployment/devops-app -n production
```

## Terraform and Ansible validation
```bash
cd terraform
terraform fmt -check
terraform init
terraform validate
terraform plan
cd ..
ansible-playbook -i ansible/inventory.ini ansible/site.yml --syntax-check
ansible-playbook -i ansible/inventory.ini ansible/site.yml --check
```

## Blue-Green deployment example commands
```bash
# Apply the candidate release and inspect readiness before shifting traffic.
kubectl get deployments,pods -n production
kubectl rollout status deployment/devops-app -n production
# Switch the Service selector only after green candidate verification (edit selector labels).
# If validation fails, switch the selector back to blue and/or run:
kubectl rollout undo deployment/devops-app -n production
```
