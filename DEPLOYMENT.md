# 🚀 Deployment Guide

## Prerequisites

### AWS Setup
1. **AWS Account** with Bedrock access
2. **IAM User** with the following permissions:
   - `bedrock:InvokeModel`
   - `bedrock:ApplyGuardrail`
   - `bedrock:GetGuardrail`

### Required Services
- **AWS Bedrock** with Nova Micro model access
- **AWS Bedrock Guardrails** (2 guardrails configured)

## Environment Configuration

1. **Copy environment template:**
```bash
cp .env.example .env
```

2. **Configure AWS credentials in `.env`:**
```env
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_actual_access_key
AWS_SECRET_ACCESS_KEY=your_actual_secret_key
GUARDRAIL_ID=your_first_guardrail_id
GUARDRAIL_ID_2=your_second_guardrail_id
```

## Local Development

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Test the system:**
```bash
python test_system.py
```

3. **Run the application:**
```bash
python main.py
```

4. **Access the application:**
Open http://localhost:8000 in your browser

## Docker Deployment

1. **Build and run with Docker Compose:**
```bash
# Set environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export GUARDRAIL_ID=your_guardrail_1
export GUARDRAIL_ID_2=your_guardrail_2

# Start the application
docker-compose up -d
```

2. **Or build manually:**
```bash
docker build -t voice-assistant .
docker run -p 8000:8000 \
  -e AWS_ACCESS_KEY_ID=your_key \
  -e AWS_SECRET_ACCESS_KEY=your_secret \
  -e GUARDRAIL_ID=your_guardrail_1 \
  -e GUARDRAIL_ID_2=your_guardrail_2 \
  voice-assistant
```

## Production Deployment

### AWS ECS/Fargate
1. Push Docker image to ECR
2. Create ECS task definition with environment variables
3. Deploy to ECS cluster

### AWS Lambda (Serverless)
1. Package application with dependencies
2. Configure environment variables in Lambda
3. Set up API Gateway for HTTP endpoints

### Traditional Server
1. Install Python 3.8+ and dependencies
2. Configure environment variables
3. Use process manager (PM2, systemd, etc.)
4. Set up reverse proxy (nginx, Apache)

## Security Considerations

### Environment Variables
- Never commit `.env` files to version control
- Use AWS Secrets Manager or Parameter Store in production
- Rotate credentials regularly

### Network Security
- Use HTTPS in production
- Configure proper CORS settings
- Implement rate limiting
- Use VPC and security groups in AWS

### Monitoring
- Enable CloudWatch logging
- Set up health check endpoints
- Monitor guardrail violation rates
- Track response times and error rates

## Troubleshooting

### Common Issues

**"Model identifier is invalid"**
- Verify Nova Micro model access in your AWS region
- Check Bedrock service availability

**"Guardrail not found"**
- Verify guardrail IDs are correct
- Ensure guardrails are in the same region
- Check IAM permissions for Bedrock guardrails

**"Credentials not found"**
- Verify AWS credentials in `.env` file
- Check IAM user permissions
- Ensure credentials are not expired

### Health Checks
- **Application**: http://localhost:8000/api/health
- **System Test**: `python test_system.py`
- **Logs**: Check console output for errors

## Performance Tuning

### Model Configuration
- Adjust `MODEL_TEMPERATURE` for response creativity
- Modify `MODEL_MAX_TOKENS` for response length
- Tune `MODEL_TOP_P` for response diversity

### Application Settings
- Increase `SESSION_TIMEOUT` for longer conversations
- Adjust `LOG_LEVEL` for debugging vs performance
- Configure `DEBUG=False` in production

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review application logs
3. Test with `python test_system.py`
4. Verify AWS service status