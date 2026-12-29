import os

from infrastructure.factories.infrastructure_factory import InfrastructureFactory
from infrastructure.factories.aws_factory import AwsInfrastructureFactory


def create_infrastructure_factory() -> InfrastructureFactory:
    provider = os.getenv("INFRASTRUCTURE_PROVIDER", "AWS")

    match provider:
        case "AWS":
            return AwsInfrastructureFactory()
        case _:
            raise ValueError(f"Unsupported infrastructure provider: {provider}")