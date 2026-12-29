from http import HTTPStatus
from aws_lambda_powertools import Logger, Tracer
from aws_lambda_powertools.event_handler import APIGatewayRestResolver, CORSConfig
from aws_lambda_powertools.event_handler.exceptions import (
    BadRequestError,
    NotFoundError,
)
from presentation.dependencies import monitor_service, check_service, incident_service
from application.monitor_service import CreateMonitorRequest, UpdateMonitorRequest

logger = Logger()
tracer = Tracer()
app = APIGatewayRestResolver(cors=CORSConfig(allow_origin="*", allow_headers=["Content-Type"], max_age=300))

@app.get("/monitors")
@tracer.capture_method
def list_monitors():
    return [item.to_dict() for item in monitor_service.list()]


@app.post("/monitors")
@tracer.capture_method
def create_monitor():
    body = app.current_event.json_body or {}
    try:
        monitor = monitor_service.create(CreateMonitorRequest(
            name=body.get("name", ""),
            url=body.get("url", ""),
            interval_seconds=body.get("interval_seconds"),
            timeout_seconds=body.get("timeout_seconds"),
            expected_status=body.get("expected_status"),
            failure_threshold=body.get("failure_threshold"),
        ))
        return monitor.to_dict(), HTTPStatus.CREATED
    except ValueError as error:
        raise BadRequestError(str(error))


@app.get("/monitors/<monitor_id>")
@tracer.capture_method
def get_monitor(monitor_id):
    monitor = monitor_service.get(monitor_id)
    if not monitor:
        raise NotFoundError("Monitor not found")
    return monitor.to_dict()


@app.put("/monitors/<monitor_id>")
@tracer.capture_method
def update_monitor(monitor_id):
    body = app.current_event.json_body or {}
    try:
        monitor = monitor_service.update(monitor_id, UpdateMonitorRequest(
            name=body.get("name"),
            url=body.get("url"),
            interval_seconds=body.get("interval_seconds"),
            timeout_seconds=body.get("timeout_seconds"),
            expected_status=body.get("expected_status"),
            failure_threshold=body.get("failure_threshold"),
        ))
        if not monitor:
            raise NotFoundError("Monitor not found")
        return monitor.to_dict()
    except ValueError as error:
        raise BadRequestError(str(error))


@app.post("/monitors/<monitor_id>/enable")
@tracer.capture_method
def enable_monitor(monitor_id):
    monitor = monitor_service.set_enabled(monitor_id, True)
    if not monitor:
        raise NotFoundError("Monitor not found")
    return monitor.to_dict()


@app.post("/monitors/<monitor_id>/disable")
@tracer.capture_method
def disable_monitor(monitor_id):
    monitor = monitor_service.set_enabled(monitor_id, False)
    if not monitor:
        raise NotFoundError("Monitor not found")
    return monitor.to_dict()


@app.delete("/monitors/<monitor_id>")
@tracer.capture_method
def delete_monitor(monitor_id):
    if not monitor_service.delete(monitor_id):
        raise NotFoundError("Monitor not found")
    return {"deleted": True}


@app.get("/monitors/<monitor_id>/checks")
@tracer.capture_method
def list_checks(monitor_id):
    limit = 100
    if not monitor_service.get(monitor_id):
        raise NotFoundError("Monitor not found")
    return [item.to_dict() for item in check_service.list_by_monitor(monitor_id, limit)]


@app.get("/monitors/<monitor_id>/incidents")
@tracer.capture_method
def list_incidents(monitor_id):
    if not monitor_service.get(monitor_id):
        raise NotFoundError("Monitor not found")
    return [item.to_dict() for item in incident_service.list_by_monitor(monitor_id)]


@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    return app.resolve(event, context)