"""Audit trail of changes made through the service."""
from . import config
from . import ttl


class AuditTrail:
    def __init__(self):
        self.entries = []

    def log(self, action, ref):
        self.entries.append((action, ref))

    def expires_in(self):
        return ttl.compute_ttl(config.AUDIT_RETENTION_BASE, hits=1)

    def actions_for(self, ref):
        return [a for a, r in self.entries if r == ref]
