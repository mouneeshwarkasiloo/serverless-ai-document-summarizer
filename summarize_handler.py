import json
import os
import urllib.parse
from datetime import datetime, timezone

import boto3

s3 = boto3.client("s3")
bedrock = boto3.client("bedrock-runtime")
table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
MODEL_ID = os.environ["MODEL_ID"]
MAX_CHARS = 20000

PROMPT = """Summarize the document below.
Return ONLY valid JSON with two keys:
"summary": 3-5 sentences,
"key_points": a list of 3-6 short strings.

Document:
{text}"""


def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

        body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        text = body.decode("utf-8", errors="ignore")[:MAX_CHARS]

        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user",
                       "content": [{"text": PROMPT.format(text=text)}]}],
            inferenceConfig={"maxTokens": 800, "temperature": 0.2},
        )
        output = response["output"]["message"]["content"][0]["text"]

        try:
            result = json.loads(output)
        except json.JSONDecodeError:
            result = {"summary": output, "key_points": []}

        table.put_item(Item={
            "document_id": key,
            "summary": result.get("summary", ""),
            "key_points": result.get("key_points", []),
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        print(f"Summarized {key}")

    return {"statusCode": 200}
