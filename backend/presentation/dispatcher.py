import time

from aws_lambda_powertools import Logger, Tracer

from presentation.dependencies import dispatcher_service

logger = Logger()
tracer = Tracer()

@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    dispatched = dispatcher_service.dispatch(time.time())
    return {"dispatched": dispatched}