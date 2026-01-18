pipeline {
    agent any

    parameters {
        choice(name: 'ENV', choices: ['test', 'dev', 'prod'], description: '运行环境')
        choice(name: 'MARKER', choices: ['smoke', 'regression', 'all'], description: '用例标签')
        string(name: 'PARALLEL', defaultValue: '0', description: '并发数，0表示不并发')
    }

    environment {
        PYTHONPATH = "${WORKSPACE}"
    }

    stages {
        stage('检出代码') {
            steps {
                checkout scm
            }
        }

        stage('安装依赖') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('运行测试') {
            steps {
                script {
                    def marker = params.MARKER == 'all' ? '' : "-m ${params.MARKER}"
                    def parallel = params.PARALLEL == '0' ? '' : "-n ${params.PARALLEL}"

                    sh """
                        . venv/bin/activate
                        pytest --env=${params.ENV} ${marker} ${parallel} --alluredir=reports/allure-results || true
                    """
                }
            }
        }
    }

    post {
        always {
            allure includeProperties: false,
                   results: [[path: 'reports/allure-results']]

            cleanWs()
        }
        failure {
            echo '测试执行失败，请检查日志'
        }
        success {
            echo '测试执行成功'
        }
    }
}
