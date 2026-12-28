import os
from dataclasses import dataclass

from botocore.exceptions import ClientError

from domain.models.check import CheckResult
from domain.repositories.check_result_repository import CheckResultRepository
from infrastructure.aws_resources import DynamoTable

class DynamoCheckResultRepository(CheckResultRepository):
    def __init__(self, table: DynamoTable | None = None):
        self.table = table or DynamoTable(
            os.environ.get("CHECK_RESULT_TABLE", "check-results-local")
        )

    def save_check_result_if_new(self, result: CheckResult) -> bool:
        item = CheckResultDataModel.from_domain(result).to_item()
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
            CheckResultDataModel.from_item(item).to_domain()
            for item in items[:limit]
        ]


@dataclass
class CheckResultDataModel:
    id: str
    monitor_id: str
    timestamp: str
    status_code: int | None
    response_time_ms: int
    success: bool
    failure_reason: str | None

    @classmethod
    def from_domain(cls, result: CheckResult) -> "CheckResultDataModel":
        return cls(
            id=result.id,
            monitor_id=result.monitor_id,
            timestamp=result.timestamp,
            status_code=result.status_code,
            response_time_ms=result.response_time_ms,
            success=result.success,
            failure_reason=result.failure_reason,
        )

    @classmethod
    def from_item(cls, item: dict) -> "CheckResultDataModel":
        return cls(
            id=item["id"],
            monitor_id=item["monitor_id"],
            timestamp=item["timestamp"],
            status_code=int(item["status_code"]) if item.get("status_code") is not None else None,
            response_time_ms=int(item["response_time_ms"]),
            success=bool(item["success"]),
            failure_reason=item.get("failure_reason"),
        )

    def to_item(self) -> dict:
        return {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "timestamp": self.timestamp,
            "status_code": self.status_code,
            "response_time_ms": self.response_time_ms,
            "success": self.success,
            "failure_reason": self.failure_reason,
        }

    def to_domain(self) -> CheckResult:
        return CheckResult(
            id=self.id,
            monitor_id=self.monitor_id,
            timestamp=self.timestamp,
            status_code=self.status_code,
            response_time_ms=self.response_time_ms,
            success=self.success,
            failure_reason=self.failure_reason,
        )
