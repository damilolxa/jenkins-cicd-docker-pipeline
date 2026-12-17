pipeline {
    agent any

    environment {
        // Change to your own Docker Hub username/repository (a private repo works too)
        IMAGE_NAME = 'your-dockerhub-username/todo-api'
        // Tag every image with the build number so each one can be traced back to a build
        IMAGE_TAG  = "1.0.${env.BUILD_NUMBER}"
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install and lint') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -q -r requirements-dev.txt
                    flake8 app tests --max-line-length=100
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . venv/bin/activate
                    pytest -v --junitxml=test-results.xml
                '''
            }
            post {
                always {
                    junit 'test-results.xml'
                }
            }
        }

        stage('Build image') {
            steps {
                sh "docker build --build-arg APP_VERSION=${IMAGE_TAG} -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ."
            }
        }

        stage('Smoke test container') {
            steps {
                sh '''
                    docker rm -f todo-smoke 2>/dev/null || true
                    docker run -d --name todo-smoke -p 5055:5000 ${IMAGE_NAME}:${IMAGE_TAG}
                    for i in 1 2 3 4 5; do
                        curl -fs http://localhost:5055/health && exit 0
                        sleep 2
                    done
                    echo "Container never became healthy" && docker logs todo-smoke && exit 1
                '''
            }
            post {
                always {
                    sh 'docker rm -f todo-smoke || true'
                }
            }
        }

        stage('Push to Docker Hub') {
            // Multibranch jobs push only from main; a plain Pipeline job (no branch name) always pushes
            when {
                expression { env.BRANCH_NAME == null || env.BRANCH_NAME == 'main' }
            }
            steps {
                // 'dockerhub-creds' is a Username + Password (access token) credential saved in Jenkins
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                                                  usernameVariable: 'DOCKER_USER',
                                                  passwordVariable: 'DOCKER_TOKEN')]) {
                    sh '''
                        echo "$DOCKER_TOKEN" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push ${IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${IMAGE_NAME}:latest
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
            sh "docker image rm ${IMAGE_NAME}:${IMAGE_TAG} ${IMAGE_NAME}:latest || true"
        }
        success {
            echo "Pushed ${IMAGE_NAME}:${IMAGE_TAG}"
        }
        failure {
            echo 'Pipeline failed. Check the stage logs above.'
        }
    }
}
