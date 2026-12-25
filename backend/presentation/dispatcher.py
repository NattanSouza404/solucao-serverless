import time
from aws_lambda_powertools import Logger, Tracer
from infrastructure.monitor_repository import DynamoMonitorRepository
from infrastructure.sqs_queue import SqsJobQueue
from application.check.check_service import DispatcherService

logger = Logger()
tracer = Tracer()
use_case = DispatcherService(DynamoMonitorRepository(), SqsJobQueue())


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    dispatched = use_case.dispatch(time.time())
    return {"dispatched": dispatched}