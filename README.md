# Serverless AI Document Summarizer

An event-driven serverless application on AWS. Uploading a text
document to S3 automatically generates a summary and key points using
Claude on Amazon Bedrock. Results are stored in DynamoDB and served
through a REST API.

## Architecture
S3 upload -> Lambda (summarize) -> Bedrock (Claude) -> DynamoDB
Client -> API Gateway (GET /summary) -> Lambda (get_summary) -> DynamoDB

## Tech Stack
Python, boto3, AWS S3, Lambda, Bedrock, DynamoDB, API Gateway,
IAM, CloudWatch

## Setup
1. Create an S3 bucket.
2. Create a DynamoDB table with partition key `document_id` (String).
3. Enable model access for Claude in the Amazon Bedrock console.
4. Create Lambda `summarize` from summarize_handler.py with env vars
   TABLE_NAME and MODEL_ID. Attach a role using iam-policy.json.
5. Add an S3 trigger on the bucket (event: PUT, suffix: .txt).
6. Create Lambda `get_summary` from get_summary_handler.py.
7. Create an API Gateway REST API: GET /summary -> get_summary Lambda.

## Usage
Upload sample.txt to the bucket, then call:
GET https://<api-id>.execute-api.<region>.amazonaws.com/<stage>/summary?document_id=sample.txt

## Security
- Least-privilege IAM roles
- No credentials in code; Lambda uses its execution role
- CloudWatch logs for monitoring

## Limitations / Future Work
- Plain text only (add PDF support with Textract)
- Input truncated to 20,000 characters
- Add API authentication and a simple upload UI
