pipeline {
    agent any

    stages {
        stage('Install') {
            steps {
                sh 'python3 -m venv .venv'
                sh '.venv/bin/pip install -r requirements.txt'
            }
        }

        stage('Risk Score') {
            steps {
                sh 'git fetch origin main:refs/remotes/origin/main'
                sh '''
                    . .venv/bin/activate
                    python ml/generate_history.py
                    python ml/train.py
                    python ml/predict_risk.py origin/main
                    python ml/flaky.py
                '''
                script {
                    env.RISK = readFile('risk_level.txt').trim()
                }
            }
        }

        stage('Checks') {
            parallel {
                stage('Lint') {
                    steps {
                        sh '.venv/bin/flake8 app tests --max-line-length 100'
                    }
                }
                stage('Tests') {
                    steps {
                        script {
                            if (env.RISK == 'LOW') {
                                sh '.venv/bin/pytest tests -m core -v'
                            } else {
                                sh '.venv/bin/pytest tests -v'
                            }
                        }
                    }
                }
            }
        }

        stage('Performance Gate') {
            when {
                changeRequest()
            }
            steps {
                sh '''
                    git checkout origin/main -- app
                    .venv/bin/python -m perf.measure perf/baseline.json
                    git checkout HEAD -- app
                    .venv/bin/python -m perf.measure perf/current.json
                    .venv/bin/python perf/perf_gate.py
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'risk_comment.md, quarantine.txt', allowEmptyArchive: true
        }
        failure {
            sh '''
                if [ -f risk_comment.md ]; then cat risk_comment.md; fi
                if [ -f quarantine.txt ]; then cat quarantine.txt; fi
            '''
        }
    }
}
