"""Seed sample rows when the pgvector table is empty."""

from sqlalchemy.orm import Session, sessionmaker

from models import LOCATION_EMBEDDING_DIM, Location


SAMPLE_LOCATIONS: list[tuple[str, list[float]]] = [
    ("Seeded — Convention Center", [0.88, 0.06, 0.03, 0.03]),
    ("Seeded — Old Harbor", [0.07, 0.85, 0.05, 0.03]),
    ("Seeded — Hills Observatory", [0.12, 0.08, 0.78, 0.02]),
]


def seed_locations_if_empty(session_factory: sessionmaker[Session]) -> None:
    with session_factory() as db:
        existing = db.query(Location).first()
        if existing:
            return
        for name, emb in SAMPLE_LOCATIONS:
            assert len(emb) == LOCATION_EMBEDDING_DIM
            db.add(Location(name=name, embedding=emb))
        db.commit()
