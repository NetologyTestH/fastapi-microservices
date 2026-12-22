pipeline {
    agent any

    stages {
        stage('Install') {
            steps {
                sh 'python -m pip install --upgrade pip'
                sh 'pip install -r todo_app/requirements.txt -r shorturl_app/requirements.txt -r requirements-dev.txt'
            }
        }
        stage('Lint') {
            steps {
                sh 'ruff check todo_app shorturl_app'
                sh 'bandit -r todo_app/main.py shorturl_app/main.py -ll'
            }
        }
        stage('Test') {
            steps {
                dir('todo_app') {
                    sh 'python -m pytest tests/ -v'
                }
                dir('shorturl_app') {
                    sh 'python -m pytest tests/ -v'
                }
            }
        }
        stage('Docker Build') {
            steps {
                sh 'docker build -t todo-service:${BUILD_NUMBER} todo_app/'
                sh 'docker build -t shorturl-service:${BUILD_NUMBER} shorturl_app/'
            }
        }
        stage('Docker Push') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh 'echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin'
                    sh 'docker tag todo-service:${BUILD_NUMBER} ${DOCKER_USER}/todo-service:latest'
                    sh 'docker tag shorturl-service:${BUILD_NUMBER} ${DOCKER_USER}/shorturl-service:latest'
                    sh 'docker push ${DOCKER_USER}/todo-service:latest'
                    sh 'docker push ${DOCKER_USER}/shorturl-service:latest'
                }
            }
        }
        stage('Deploy') {
            steps {
                sh 'echo "Deploy step: would run docker compose up -d or kubectl apply"'
            }
        }
    }

    post {
        success {
            echo 'Pipeline succeeded'
        }
        failure {
            echo 'Pipeline failed'
        }
    }
}
