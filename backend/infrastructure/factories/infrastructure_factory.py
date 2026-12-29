from typing import Protocol

from domain.ports.monitor_repository import MonitorRepository
from domain.ports.check_result_repository import CheckResultRepository
from domain.ports.incident_repository import IncidentRepository
from domain.ports.check_queue import CheckQueue
from domain.ports.http_checker import HttpChecker


class InfrastructureFactory(Protocol):

    def create_monitor_repository(self) -> MonitorRepository:
        ...

    def create_check_result_repository(self) -> CheckResultRepository:
        ...

    def create_incident_repository(self) -> IncidentRepository:
        ...

    def create_check_queue(self) -> CheckQueue:
        ...

    def create_http_checker(self) -> HttpChecker:
        ...
