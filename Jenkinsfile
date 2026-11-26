pipeline {
  agent any

  environment {
    APP_NAME = 'orderflow-api'
    IMAGE_TAG = "${env.GIT_COMMIT?.take(8) ?: 'local'}"
    K8S_NAMESPACE = 'devops-capstone'
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Lint & SAST') {
      steps {
        sh 'python3 -m pip install -q flake8 bandit'
        sh 'flake8 app'
        sh 'bandit -r app -c security/bandit.yaml -x app/tests'
      }
    }

    stage('Test & Coverage') {
      steps {
        sh 'python3 -m pip install -q -r app/requirements.txt pytest httpx'
        sh 'pytest --junitxml=junit-report.xml'
      }
      post {
        always {
          junit allowEmptyResults: true, testResults: 'junit-report.xml'
        }
      }
    }

    stage('Container Build & Trivy Scan') {
      steps {
        sh "docker build -t ${APP_NAME}:${IMAGE_TAG} ."
        sh "trivy image --exit-code 1 --severity CRITICAL,HIGH --ignore-unfixed ${APP_NAME}:${IMAGE_TAG}"
      }
    }

    stage('Terraform Plan') {
      steps {
        dir('infra/terraform') {
          sh 'terraform fmt -check -recursive'
          sh 'terraform init -backend=false'
          sh 'terraform validate'
        }
      }
    }

    stage('Canary Deploy & Verification') {
      steps {
        sh 'kubectl apply -f k8s/base/'
        sh 'kubectl apply -f k8s/strategies/canary/'
        sh './scripts/canary_promote.sh --dry-run'
      }
    }
  }

  post {
    failure {
      echo 'Pipeline failed — triggering automated Kubernetes rollback'
      sh 'kubectl rollout undo deployment/orderflow-stable -n ${K8S_NAMESPACE} || true'
    }
  }
}
