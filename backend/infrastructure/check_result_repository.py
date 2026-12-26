import os
from typing import TYPE_CHECKING

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from domain.models.check import CheckResult
from domain.repositories.check_result_repository import CheckResultRepository

from infrastructure.aws_resources import DynamoTable

class DynamoCheckResultRepository(CheckResultRepository):
    table: DynamoTable
    
    def __init__(self, table=None):
        if table is not None:
            self.table = table
        else:
            self.table: DynamoTable = DynamoTable(
                os.environ.get("CHECK_RESULT_TABLE", "check-results-local")
            )

    def save_check_result(self, result: CheckResult) -> bool:
        item = {
            "PK": f"MONITOR#{result.monitor_id}",
            "SK": f"CHECK#{result.timestamp}#{result.id}",
            "id": result.id,
            "monitor_id": result.monitor_id,
            "timestamp": result.timestamp,
            "status_code": result.status_code,
            "response_time_ms": result.response_time_ms,
            "success": result.success,
            "failure_reason": result.failure_reason,
        }
        try:
            self.table.put_item(Item=item, ConditionExpression="attribute_not_exists(PK)")
            return True
        except ClientError as error:
            if error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
                return False
            raise

    def list_check_results(self, monitor_id: str, limit: int = 100) -> list[CheckResult]:
        response = self.table.query(
            KeyConditionExpression=Key("PK").eq(f"MONITOR#{monitor_id}") & Key("SK").begins_with("CHECK#"),
            ScanIndexForward=False,
            Limit=limit,
        )
        results = []
        for item in response["Items"]:
            results.append(self.table.from_items([item])[0])
            
        return results