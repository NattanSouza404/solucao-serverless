import os
import time

from application.check.dispatcher_service import DispatcherService
from infrastructure.monitor_repository import DynamoMonitorRepository
from infrastructure.aws_resources import SqsQueue

from aws_lambda_powertools import Logger, Tracer

logger = Logger()
tracer = Tracer()
use_case = DispatcherService(
    DynamoMonitorRepository(),
    SqsQueue(os.environ["CHECK_QUEUE_URL"])
)


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    dispatched = use_case.dispatch(time.time())
    return {"dispatched": dispatched}