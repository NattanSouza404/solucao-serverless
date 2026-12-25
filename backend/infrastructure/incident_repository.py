import os

from boto3.dynamodb.conditions import Key

from domain.models.incident import Incident, IncidentState
from domain.repositories.incident_repository import IncidentRepository
from infrastructure.dynamodb_utils import items_from, table_from_env


class DynamoIncidentRepository(IncidentRepository):
    def __init__(self, table=None):
        if table is not None:
            self.table = table
        else:
            self.table = table_from_env(os.environ.get("INCIDENT_TABLE", "incidents-local"))

    def open_or_keep_incident(self, incident: Incident) -> None:
        pk = f"MONITOR#{incident.monitor_id}"
        existing = self.table.get_item(Key={"PK": pk, "SK": "INCIDENT#open"}).get("Item")
        if existing and existing.get("state") == "OPEN":
            return
        item = {
            "PK": pk,
            "SK": "INCIDENT#open",
            "id": "open",
            "monitor_id": incident.monitor_id,
            "state": "OPEN",
            "opened_at": incident.opened_at,
            "resolved_at": None,
            "failure_count": incident.failure_count,
        }
        self.table.put_item(Item=item)

    def resolve_incident(self, monitor_id: str, resolved_at: str) -> None:
        key = {"PK": f"MONITOR#{monitor_id}", "SK": "INCIDENT#open"}
        existing = self.table.get_item(Key=key).get("Item")
        if not existing or existing.get("state") != "OPEN":
            return
        self.table.update_item(
            Key=key,
            UpdateExpression="SET #state = :resolved, resolved_at = :resolved_at",
            ExpressionAttributeNames={"#state": "state"},
            ExpressionAttributeValues={
                ":resolved": "RESOLVED",
                ":resolved_at": resolved_at,
            },
        )

    def list_incidents(self, monitor_id: str) -> list[Incident]:
        response = self.table.query(
            KeyConditionExpression=Key("PK").eq(f"MONITOR#{monitor_id}") & Key("SK").begins_with("INCIDENT#"),
            ScanIndexForward=False,
        )
        return [
            Incident(
                id=item["id"],
                monitor_id=item["monitor_id"],
                state=IncidentState(item["state"]),
                opened_at=item["opened_at"],
                resolved_at=item.get("resolved_at"),
                failure_count=int(item.get("failure_count", 0)),
            )
            for item in items_from(response)
        ]