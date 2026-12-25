import json
import os
from dataclasses import asdict
import boto3


class SqsJobQueue:
    def __init__(self, queue_url: str | None = None):
        endpoint = os.environ.get("AWS_ENDPOINT_URL") or os.environ.get("MINISTACK_ENDPOINT")
        self.queue_url = queue_url or os.environ.get("CHECK_QUEUE_URL") or ""
        if not self.queue_url:
            raise RuntimeError("CHECK_QUEUE_URL is required")
        self.client = boto3.client(
            "sqs",
            endpoint_url=endpoint,
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
        )

    def publish(self, job) -> None:
        params = {
            "QueueUrl": self.queue_url,
            "MessageBody": json.dumps(asdict(job)),
        }
        if ".fifo" in self.queue_url:
            params["MessageGroupId"] = "monitor-checks"
            params["MessageDeduplicationId"] = job.job_id
        self.client.send_message(**params)