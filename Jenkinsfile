pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        APP_PORT = '5000'
        MYSQL_DATABASE = 'devops'
        MYSQL_USER = 'appuser'

        MYSQL_PASSWORD = credentials('flask-mysql-password')
        MYSQL_ROOT_PASSWORD = credentials('flask-mysql-root-password')

        TEST_IMAGE_REPOSITORY = 'two-tier-flask-tests'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    docker build \
                        --target test \
                        --tag "${TEST_IMAGE_REPOSITORY}:${BUILD_NUMBER}" \
                        .

                    docker run \
                        --rm \
                        "${TEST_IMAGE_REPOSITORY}:${BUILD_NUMBER}"
                '''
            }
        }

        stage('Validate Compose') {
            steps {
                sh 'docker compose config --quiet'
            }
        }

        stage('Build Application') {
            steps {
                sh 'docker compose build --pull'
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker compose up \
                        --detach \
                        --remove-orphans \
                        --wait \
                        --wait-timeout 120
                '''
            }
        }

        stage('Smoke Test') {
            steps {
                sh '''
                    docker compose exec -T flask \
                        python -c "import json, urllib.request; response = urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=5); print(json.load(response))"

                    docker compose ps
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD pipeline completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Collecting container diagnostics.'

            sh 'docker compose ps || true'
            sh 'docker compose logs --no-color --tail=100 || true'
        }

        always {
            sh '''
                docker image rm \
                    "${TEST_IMAGE_REPOSITORY}:${BUILD_NUMBER}" \
                    >/dev/null 2>&1 || true
            '''
        }
    }
}