import os

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from domain.models.check import CheckResult
from domain.repositories.check_result_repository import CheckResultRepository
from infrastructure.dynamodb_utils import client_error_code, items_from, table_from_env


class DynamoCheckResultRepository(CheckResultRepository):
    def __init__(self, table=None):
        if table is not None:
            self.table = table
        else:
            self.table = table_from_env(os.environ.get("CHECK_RESULT_TABLE", "check-results-local"))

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
            if client_error_code(error) == "ConditionalCheckFailedException":
                return False
            raise

    def list_check_results(self, monitor_id: str, limit: int = 100) -> list[CheckResult]:
        response = self.table.query(
            KeyConditionExpression=Key("PK").eq(f"MONITOR#{monitor_id}") & Key("SK").begins_with("CHECK#"),
            ScanIndexForward=False,
            Limit=limit,
        )
        results = []
        for item in items_from(response):
            results.append(CheckResult(
                id=item["id"],
                monitor_id=item["monitor_id"],
                timestamp=item["timestamp"],
                status_code=int(item["status_code"]) if item.get("status_code") is not None else None,
                response_time_ms=int(item["response_time_ms"]),
                success=bool(item["success"]),
                failure_reason=item.get("failure_reason"),
            ))
        return results