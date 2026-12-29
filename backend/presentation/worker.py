import json
from aws_lambda_powertools import Logger, Tracer
from domain.ports.check_queue import CheckJob
from presentation.dependencies import worker_service

logger = Logger()
tracer = Tracer()

@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    for record in event.get("Records", []):
        worker_service.process(CheckJob(**json.loads(record["body"])))
    return {"processed": len(event.get("Records", []))}