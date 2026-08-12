"""A small corpus so the hosted demo answers something on the first click.

Serverless instances do not share memory, so an ingest call on one request is
not visible to the next one. Seeding at import time gives every instance the
same corpus and keeps the demo deterministic.
"""

from __future__ import annotations

SEED_DOCUMENTS: list[dict[str, str]] = [
    {
        "id": "handbook-backups",
        "title": "Backup and restore handbook",
        "text": (
            "Enterprise backups are encrypted with AES-256 at rest and retained for 30 days. "
            "Restore drills run every quarter and the recovery point objective is 4 hours. "
            "Customers on the Starter plan keep 7 days of backups instead of 30."
        ),
    },
    {
        "id": "handbook-access",
        "title": "Access control handbook",
        "text": (
            "Production database access requires a break glass request approved by two engineers. "
            "Approvals expire after 8 hours and every session is recorded in the audit log. "
            "Personal accounts never hold standing production credentials."
        ),
    },
    {
        "id": "handbook-incidents",
        "title": "Incident response handbook",
        "text": (
            "A Sev-1 incident pages the on call engineer within 5 minutes and opens a shared channel. "
            "The first responder owns communication until a dedicated incident commander takes over. "
            "A written postmortem is due within 5 working days and is blameless by policy."
        ),
    },
]


def seed(service) -> None:
    for document in SEED_DOCUMENTS:
        service.ingest(document["id"], document["title"], document["text"])
