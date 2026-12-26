import json
import os
from dataclasses import asdict, is_dataclass
from typing import Any, cast, TYPE_CHECKING
from domain.repositories.job_queue import CheckJob

import boto3

from botocore.exceptions import ClientError

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import Table
    from mypy_boto3_sqs.client import SQSClient
    from mypy_boto3_sqs.type_defs import SendMessageRequestTypeDef


class DynamoTable:
    def __init__(self, name: str):
        self._table: Table = boto3.resource(
            "dynamodb",
            endpoint_url=os.environ.get("AWS_ENDPOINT_URL"),
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
        ).Table(name)

    def __getattr__(self, name):
        return getattr(self._table, name)

    def from_items(self, response) -> list[dict[str, Any]]:
        return cast(list[dict[str, Any]], response.get("Items", []))

    def is_conditional_check_failed(self, error: ClientError) -> bool:
        return error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException"
    

class SqsQueue:
    def __init__(self, queue_url: str):
        self.queue_url = queue_url
        self.client: SQSClient = boto3.client(
            "sqs",
            endpoint_url=os.environ.get("AWS_ENDPOINT_URL"),
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
        )

    def publish(self, job: CheckJob) -> None:
        if not is_dataclass(job) or isinstance(job, type):
            raise TypeError("job must be a dataclass instance")

        params: SendMessageRequestTypeDef = {
            "QueueUrl": self.queue_url,
            "MessageBody": json.dumps(asdict(job)),
        }

        if ".fifo" in self.queue_url:
            params["MessageGroupId"] = "monitor-checks"
            params["MessageDeduplicationId"] = job.job_id

        self.client.send_message(**params)

