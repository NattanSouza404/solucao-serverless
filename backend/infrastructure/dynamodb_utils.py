import os
from decimal import Decimal
from typing import Any, cast

import boto3
from botocore.exceptions import ClientError
from boto3.dynamodb.conditions import Key


def table_from_env(table_name: str):
    endpoint = os.environ.get("AWS_ENDPOINT_URL") or os.environ.get("MINISTACK_ENDPOINT")
    resource = boto3.resource(
        "dynamodb",
        endpoint_url=endpoint,
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
    )
    return resource.Table(table_name)


def items_from(response) -> list[dict[str, Any]]:
    return cast(list[dict[str, Any]], response.get("Items", []))


def client_error_code(error: ClientError) -> str | None:
    response = error.response
    if "Error" not in response:
        return None
    error_info = response["Error"]
    if "Code" not in error_info:
        return None
    return error_info["Code"]