pipeline {
    agent any
    
    // 1. Define the Parameters for the Rollback UI
    parameters {
        choice(name: 'PIPELINE_ACTION', choices: ['BUILD_AND_DEPLOY', 'ROLLBACK'], description: 'Choose whether to run a standard build or perform an instant artifact rollback.')
        string(name: 'ROLLBACK_VERSION', defaultValue: '', description: 'If rolling back, provide the EXACT artifact name from Nexus (e.g., react-build-v1.0.45.tar.gz)')
    }
    
    environment {
        NEXUS_PSW = credentials('nexus-admin-password')
        // 2. Dynamic Variable: Use the inputted version if rolling back, otherwise generate a new one
        PATCH_NAME = "${params.PIPELINE_ACTION == 'ROLLBACK' ? params.ROLLBACK_VERSION : 'react-build-v1.0.' + env.BUILD_NUMBER + '.tar.gz'}"
    }
    
    stages {
        stage('Security Scan') {
            when { expression { params.PIPELINE_ACTION == 'BUILD_AND_DEPLOY' } }
            steps {
                echo 'Cleaning stale lockfiles before security scan...'
                // ADDED the 'r' right here: rm -rf
                sh 'rm -rf package-lock.json node_modules' 
                
                sh '''
                    docker run --rm \
                    --volumes-from $(docker ps -q -f name=jenkins) \
                    aquasec/trivy fs --severity HIGH,CRITICAL --scanners secret,vuln --exit-code 1 /var/jenkins_home/workspace/Patch-Deployment-Pipeline_main
                '''
            }
        }

        stage('Build React App') {
            when { expression { params.PIPELINE_ACTION == 'BUILD_AND_DEPLOY' } }
            steps {
                echo 'Compiling React application...'
                sh '''
                    docker run --rm \
                    --volumes-from $(docker ps -q -f name=jenkins) \
                    -w /var/jenkins_home/workspace/Patch-Deployment-Pipeline_main \
                    node:18-alpine sh -c "npm install && npm run build"
                '''
            }
        }
        
        stage('Package Artifact') {
            when { expression { params.PIPELINE_ACTION == 'BUILD_AND_DEPLOY' } }
            steps {
                echo "Packaging the build into ${PATCH_NAME}..."
                sh 'tar -czvf ${PATCH_NAME} build/ deploy-patch.yml'
            }
        }
        
        stage('Push to Nexus Vault') {
            when { expression { params.PIPELINE_ACTION == 'BUILD_AND_DEPLOY' } }
            steps {
                echo "Uploading ${PATCH_NAME} to Nexus Vault..."
                sh 'curl -f -u admin:$NEXUS_PSW -H "Host: localhost:8081" -H "Content-Type: application/x-gzip" --upload-file ${PATCH_NAME} http://pipeline_nexus:8081/repository/patch-releases/${PATCH_NAME}'
            }
        }
        
        // 4. This stage ALWAYS runs, downloading either the fresh build OR the rollback build
        stage('Deploy to Staging') {
            steps {
                echo "Triggering Ansible to deploy ${PATCH_NAME}..."
                sh 'ansible-playbook -i target_staging, deploy-patch.yml --extra-vars "patch_name=${PATCH_NAME} nexus_psw=$NEXUS_PSW"'
            }
        }
    }
}