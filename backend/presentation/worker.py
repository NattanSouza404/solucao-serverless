import json
from aws_lambda_powertools import Logger, Tracer
from infrastructure.monitor_repository import DynamoMonitorRepository
from infrastructure.check_result_repository import DynamoCheckResultRepository
from infrastructure.incident_repository import DynamoIncidentRepository
from infrastructure.http_checker import UrlCheckingHttpChecker
from application.check.dispatcher_service import CheckJob
from application.check.worker_service import WorkerService

logger = Logger()
tracer = Tracer()
use_case: WorkerService = WorkerService(
    DynamoMonitorRepository(),
    DynamoCheckResultRepository(),
    DynamoIncidentRepository(),
    UrlCheckingHttpChecker(),
)


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    for record in event.get("Records", []):
        use_case.process(CheckJob(**json.loads(record["body"])))
    return {"processed": len(event.get("Records", []))}