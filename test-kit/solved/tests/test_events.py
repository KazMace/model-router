import unittest

from stockroom.audit import AuditTrail
from stockroom.events import EventLog
from stockroom.inventory import Inventory
from stockroom.reservations import ReservationService
from stockroom.scheduler import HoldScheduler
from stockroom.serializers import reservation_from_dict, reservation_to_dict, snapshot


class EventTests(unittest.TestCase):
    def setUp(self):
        inv = Inventory()
        inv.add_item("A", 10)
        self.svc = ReservationService(inv)

    def test_events_recorded(self):
        r = self.svc.reserve("A", 1, 0, 5)
        self.svc.cancel(r.id)
        self.assertEqual(self.svc.events.names(), ["reserved", "cancelled"])

    def test_audit(self):
        r = self.svc.reserve("A", 1, 0, 5)
        self.assertEqual(self.svc.audit.actions_for(r.id), ["reserve"])

    def test_roundtrip(self):
        r = self.svc.reserve("A", 2, 1, 4)
        self.assertEqual(reservation_from_dict(reservation_to_dict(r)), r)

    def test_snapshot_mentions_reservation(self):
        self.svc.reserve("A", 2, 1, 4)
        self.assertIn('"R1"', snapshot(self.svc))

    def test_scheduler_expires(self):
        r = self.svc.reserve("A", 2, 0, 4)
        sched = HoldScheduler(self.svc)
        sched.track(r, now=100)
        self.assertEqual(sched.due(500), [])
        self.assertEqual(sched.expire(2000), [r.id])
        self.assertFalse(r.active)

    def test_standalone_logs(self):
        log, trail = EventLog(), AuditTrail()
        log.record("x", a=1)
        trail.log("act", "R1")
        self.assertEqual(log.last(), ("x", {"a": 1}))
        self.assertEqual(trail.entries, [("act", "R1")])


if __name__ == "__main__":
    unittest.main()
