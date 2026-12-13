import json
import os

import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def lambda_handler(event, context):
    params = event.get("queryStringParameters") or {}
    doc_id = params.get("document_id")

    if not doc_id:
        return _resp(400, {"error": "document_id is required"})

    item = table.get_item(Key={"document_id": doc_id}).get("Item")
    if not item:
        return _resp(404, {"error": "Summary not found"})
    return _resp(200, item)


def _resp(code, body):
    return {"statusCode": code,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body)}
