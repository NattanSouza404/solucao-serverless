import os

from botocore.exceptions import ClientError

from domain.models.check import CheckResult, HttpOutcome
from domain.repositories.check_result_repository import CheckResultRepository
from infrastructure.aws_resources import DynamoTable


class DynamoCheckResultRepository(CheckResultRepository):
    def __init__(self, table: DynamoTable | None = None):
        self.table = table or DynamoTable(
            os.environ.get("CHECK_RESULT_TABLE", "check-results-local")
        )

    def save_check_result_if_new(self, result: CheckResult) -> bool:
        item = {
            "id": result.id,
            "monitor_id": result.monitor_id,
            "timestamp": result.timestamp,
            "status_code": result.outcome.status_code,
            "response_time_ms": result.outcome.response_time_ms,
            "success": result.success,
            "failure_reason": result.outcome.failure_reason,
        }
        try:
            self.table.put_item(
                Item=item,
                ConditionExpression="attribute_not_exists(id)"
            )
            
            return True
        except ClientError as error:
            if self.table.is_conditional_check_failed(error):
                return False
            raise

    def list_check_results(self, monitor_id: str, limit: int = 100) -> list[CheckResult]:
        response = self.table.scan(
            FilterExpression="monitor_id = :mid",
            ExpressionAttributeValues={":mid": monitor_id},
        )
        
        items = self.table.from_items(response)
        items.sort(
            key=lambda x: x.get("timestamp", ""),
            reverse=True
        )

        return [
            CheckResult(
                id=item["id"],
                monitor_id=item["monitor_id"],
                timestamp=item["timestamp"],
                success=bool(item["success"]),
                outcome=HttpOutcome(
                    status_code=int(item["status_code"]) if item.get("status_code") is not None else None,
                    response_time_ms=int(item["response_time_ms"]),
                    failure_reason=item.get("failure_reason"),
                ),
            )
            for item in items[:limit]
        ]
