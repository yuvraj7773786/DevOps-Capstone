pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds(); timeout(time: 30, unit: 'MINUTES') }
  stages {
    stage('Checkout') { steps { checkout scm; script { env.IMAGE = "${env.REGISTRY}/${env.IMAGE_NAME}"; env.IMAGE_TAG = env.GIT_COMMIT.take(12) } } }
    stage('Install & Test') {
      steps {
        sh 'python3 -m venv .venv'
        sh '. .venv/bin/activate && pip install -r app/requirements.txt && pip install gunicorn && pytest -q'
      }
    }
    stage('Static & Dependency Security') {
      steps {
        sh 'pip install bandit pip-audit'
        sh 'bandit -r app -q'
        sh 'pip-audit -r app/requirements.txt'
      }
    }
    stage('Build Image') {
      steps { sh 'docker build --pull --label org.opencontainers.image.revision=$GIT_COMMIT -t $IMAGE:$IMAGE_TAG .' }
    }
    stage('Image Scan & SBOM') {
      steps {
        sh 'trivy image --exit-code 1 --severity HIGH,CRITICAL $IMAGE:$IMAGE_TAG'
        sh 'syft $IMAGE:$IMAGE_TAG -o cyclonedx-json > sbom.json'
      }
    }
    stage('Push Image') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'registry-creds', usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
          sh 'echo "$REG_PASS" | docker login $REGISTRY -u "$REG_USER" --password-stdin'
          sh 'docker push $IMAGE:$IMAGE_TAG'
        }
      }
    }
    stage('Deploy Canary') {
      steps {
        sh 'helm upgrade --install devops-app ./helm/devops-app --namespace production --create-namespace --set image.repository=$IMAGE --set image.tag=$IMAGE_TAG --set replicaCount=2 --wait --timeout 5m'
      }
    }
    stage('Smoke Test') { steps { sh 'kubectl rollout status deployment/devops-app -n production --timeout=180s && kubectl get pods -n production' } }
  }
  post { always { archiveArtifacts artifacts: 'sbom.json', allowEmptyArchive: true } success { echo 'Pipeline passed: image deployed and rollout verified.' } failure { echo 'Pipeline failed. Deployment stage will not run past failed gates; inspect archived logs.' } }
}
