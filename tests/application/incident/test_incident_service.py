from application.incident_service import (
    IncidentService, IncidentResponse
)
from domain.models.incident import Incident, IncidentState
from tests.application.fakes import (
    FakeIncidentRepository,
)

from pytest import fixture

def test_list_monitor_incidents(incident_service):
    incident_service._repo.open_or_keep_incident(Incident(
        id="i1",
        monitor_id="MONITOR-ID",
        opened_at="2026-01-01T00:00:00+00:00",
    ))

    incidents = incident_service.list_by_monitor("MONITOR-ID")

    assert len(incidents) == 1
    assert isinstance(incidents[0], IncidentResponse)
    assert incidents[0].id == "i1"
    assert incidents[0].state == IncidentState.OPEN


@fixture
def incident_service():
    return IncidentService(
        FakeIncidentRepository()
    )
