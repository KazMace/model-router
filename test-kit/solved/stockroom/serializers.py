"""Convert records to and from plain dictionaries and JSON."""
import json

from . import config
from .models import Reservation
from .ttl import compute_ttl


def reservation_to_dict(res):
    return {"id": res.id, "sku": res.sku, "qty": res.qty,
            "start": res.start, "end": res.end, "status": res.status}


def reservation_from_dict(data):
    return Reservation(data["id"], data["sku"], data["qty"],
                       data["start"], data["end"], data.get("status", "active"))


def snapshot(service):
    """Return a JSON string describing every reservation in the service."""
    body = {
        "ttl": compute_ttl(config.SNAPSHOT_TTL_BASE),
        "reservations": [reservation_to_dict(r) for r in service.store.all()],
    }
    return json.dumps(body, sort_keys=True)
