from infrastructure.factories import create_infrastructure_factory, InfrastructureFactory

from application.monitor_service import MonitorService
from application.check import DispatcherService, WorkerService, CheckService
from application.incident_service import IncidentService

factory: InfrastructureFactory = create_infrastructure_factory()

monitor_repository = factory.create_monitor_repository()
check_result_repository = factory.create_check_result_repository()
incident_repository = factory.create_incident_repository()
check_queue = factory.create_check_queue()
http_checker = factory.create_http_checker()

monitor_service = MonitorService(monitor_repository)

incident_service = IncidentService(incident_repository)

check_service = CheckService(check_result_repository)

dispatcher_service = DispatcherService(
    monitor_repository,
    check_queue
)

worker_service = WorkerService(
    monitor_repository,
    check_result_repository,
    incident_repository,
    http_checker,
)