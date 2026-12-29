import os

from infrastructure.factories.infrastructure_factory import InfrastructureFactory
from infrastructure.aws.monitor_repository import DynamoMonitorRepository
from infrastructure.aws.check_result_repository import DynamoCheckResultRepository
from infrastructure.aws.incident_repository import DynamoIncidentRepository
from infrastructure.aws.aws_resources import SqsQueue
from infrastructure.http_checker import UrlCheckingHttpChecker


class AwsInfrastructureFactory(InfrastructureFactory):

    def create_monitor_repository(self):
        return DynamoMonitorRepository()

    def create_check_result_repository(self):
        return DynamoCheckResultRepository()

    def create_incident_repository(self):
        return DynamoIncidentRepository()

    def create_check_queue(self):
        return SqsQueue(os.environ.get("CHECK_QUEUE_URL", ""))

    def create_http_checker(self):
        return UrlCheckingHttpChecker()