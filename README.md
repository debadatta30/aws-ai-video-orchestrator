# AWS Video Ad Creator with Strands Framework

An AI-powered video advertisement creation platform built with Streamlit and the Strands agent framework. This application automatically generates complete video advertisements using AWS services including Bedrock Nova, Polly, and S3.

## Features

* **AI Agent Orchestration**: Uses Strands framework for intelligent task coordination
* **Content Strategy Generation**: AI-powered content planning with Bedrock Nova Lite
* **Image Generation**: Reference image creation with placeholder generation
* **Video Creation**: Automated video generation using Amazon Bedrock Nova Reel
* **Voice Synthesis**: Professional voiceovers with Amazon Polly
* **Video Processing**: Automatic merging of video and audio tracks
* **Secure Authentication**: Cognito-based user management
* **Cloud Deployment**: ECS/Fargate deployment with CloudFront distribution

## Architecture

The application consists of:
* Streamlit web interface with Strands agent integration
* ECS/Fargate container deployment
* Application Load Balancer with CloudFront distribution
* Cognito user pool for authentication
* S3 bucket for media storage
* Integration with multiple AWS AI services 

## Architecture diagram

![Architecture diagram](img/archi_streamlit_cdk.png)

## Usage

## Prerequisites

* Python >= 3.8
* Docker Desktop
* AWS CLI configured with appropriate credentials
* AWS CDK installed (`npm install -g aws-cdk`)
* Chrome browser for development
* AWS Account with the following services enabled:
  * Amazon Bedrock (Nova Lite, Nova Reel models)
  * Amazon Polly
  * Amazon S3
  * Amazon ECS
  * Amazon Cognito

## Required AWS Permissions

Your AWS credentials need permissions for:
* Bedrock model invocation and async operations
* S3 bucket creation and object management
* Polly speech synthesis
* ECS/Fargate deployment
* Cognito user pool management
* CloudFront distribution management

## Deployment

1. **Configure the application**:
   Edit `docker_app/config_file.py` and set:
   - `STACK_NAME`: Your preferred stack name (e.g., "VideoAdCreator")
   - `CUSTOM_HEADER_VALUE`: Random string for ALB security

2. **Install CDK dependencies**:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # source .venv/bin/activate  # Linux/Mac
   pip install -r requirements.txt
   ```

3. **Deploy to AWS**:
   ```bash
   cdk bootstrap
   cdk deploy --parameters S3BucketName=your-bucket-name
   ```

4. **Create Cognito user**:
   - Go to AWS Console → Cognito → User Pools
   - Find your user pool and create a new user
   - Set username and temporary password

5. **Access the application**:
   - Use the CloudFront URL from the deployment output
   - Log in with your Cognito credentials

## Local Development

1. **Set up local environment**:
   ```bash
   cd docker_app
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Create `.env` file**:
   ```
   LOCAL_DEV=true
   S3_BUCKET_NAME=your-bucket-name
   AWS_DEFAULT_REGION=us-east-1
   ```

3. **Run locally**:
   ```bash
   streamlit run streamlit_agent.py --server.port 8080
   ```

## How It Works

1. **User Input**: Describe your desired video advertisement
2. **Content Strategy**: AI generates image, video, and audio prompts
3. **Reference Image**: Creates a placeholder reference image
4. **Video Generation**: Nova Reel creates a 6-second video
5. **Voiceover**: Polly synthesizes professional narration
6. **Final Assembly**: Merges video and audio into final advertisement

## Technology Stack

* **Frontend**: Streamlit web framework
* **Agent Framework**: Strands for AI orchestration
* **AI Services**: Amazon Bedrock (Nova Lite, Nova Reel)
* **Voice**: Amazon Polly
* **Storage**: Amazon S3
* **Deployment**: AWS CDK, ECS/Fargate, CloudFront
* **Authentication**: Amazon Cognito
* **Video Processing**: MoviePy, FFmpeg

## Some limitations

* The connection between CloudFront and the ALB is in HTTP, not SSL encrypted.
This means traffic between CloudFront and the ALB is unencrypted.
It is **strongly recommended** to configure HTTPS by bringing your own domain name and SSL/TLS certificate to the ALB.
* The provided code is intended as a demo and starting point, not production ready.
The Python app relies on third party libraries like Streamlit and streamlit-cognito-auth.
As the developer, it is your responsibility to properly vet, maintain, and test all third party dependencies.
The authentication and authorization mechanisms in particular should be thoroughly evaluated.
More generally, you should perform security reviews and testing before incorporating this demo code in a production application or with sensitive data.
* In this demo, Amazon Cognito is in a simple configuration.
Note that Amazon Cognito user pools can be configured to enforce strong password policies,
enable multi-factor authentication,
and set the AdvancedSecurityMode to ENFORCED to enable the system to detect and act upon malicious sign-in attempts.
* AWS provides various services, not implemented in this demo, that can improve the security of this application.
Network security services like network ACLs and AWS WAF can control access to resources.
You could also use AWS Shield for DDoS protection and Amazon GuardDuty for threats detection.
Amazon Inspector performs security assessments.
There are many more AWS services and best practices that can enhance security -
refer to the AWS Shared Responsibility Model and security best practices guidance for additional recommendations.
The developer is responsible for properly implementing and configuring these services to meet their specific security requirements.
* Regular rotation of secrets is recommended, not implemented in this demo.

## Project Structure

```
├── docker_app/
│   ├── streamlit_agent.py      # Main Streamlit application
│   ├── enhanced_tools.py       # AWS service integration tools
│   ├── config_file.py         # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   └── utils/
│       └── auth.py           # Cognito authentication
├── cdk/
│   └── cdk_stack.py          # AWS infrastructure definition
├── app.py                    # CDK application entry point
└── README.md
```

## Contributing

This is a demonstration project showcasing AI-powered video creation with AWS services and the Strands framework.

## Acknowledgments

* AWS Samples for Streamlit deployment patterns
* Strands framework for agent orchestration
* Amazon Bedrock team for Nova models

## Security

See [CONTRIBUTING](CONTRIBUTING.md#security-issue-notifications) for more information.

## License

This application is licensed under the MIT-0 License. See the LICENSE file.