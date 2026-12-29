from domain.models.incident import Incident
from infrastructure.aws.incident_repository import IncidentDataModel

def test_incident_datamodel_round_trip_open_incident():
    incident = Incident(
        id="i1",
        monitor_id="m1",
        opened_at="2026-01-01T00:00:00+00:00",
        resolved_at=None,
        failure_count=2,
    )

    item = IncidentDataModel.from_domain(incident).to_item()
    restored = IncidentDataModel.from_item(item).to_domain()

    assert item == {
        "id": "i1",
        "monitor_id": "m1",
        "opened_at": "2026-01-01T00:00:00+00:00",
        "failure_count": 2,
    }
    assert "resolved_at" not in item
    assert restored == incident


def test_incident_datamodel_round_trip_resolved_incident():
    incident = Incident(
        id="i2",
        monitor_id="m1",
        opened_at="2026-01-01T00:00:00+00:00",
        resolved_at="2026-01-01T00:05:00+00:00",
        failure_count=3,
    )

    item = IncidentDataModel.from_domain(incident).to_item()
    restored = IncidentDataModel.from_item(item).to_domain()

    assert item["resolved_at"] == "2026-01-01T00:05:00+00:00"
    assert restored == incident