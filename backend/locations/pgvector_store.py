"""Postgres + pgvector-backed store."""

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from models import LOCATION_EMBEDDING_DIM, Location

from locations.protocol import LocationRecord, LocationStore


def _row_to_record(row: Location) -> LocationRecord:
    return LocationRecord(id=row.id, name=row.name, embedding=list(row.embedding))


class PgVectorLocationStore:
    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def list_locations(self) -> list[LocationRecord]:
        with self._session_factory() as db:
            rows = db.scalars(select(Location).order_by(Location.id)).all()
            return [_row_to_record(r) for r in rows]

    def nearest(self, query_embedding: list[float], *, limit: int = 5) -> list[LocationRecord]:
        if len(query_embedding) != LOCATION_EMBEDDING_DIM:
            raise ValueError(
                f"query_embedding must have length {LOCATION_EMBEDDING_DIM}, got {len(query_embedding)}"
            )
        with self._session_factory() as db:
            stmt = (
                select(Location)
                .order_by(Location.embedding.l2_distance(query_embedding))
                .limit(limit)
            )
            rows = db.scalars(stmt).all()
            return [_row_to_record(r) for r in rows]


def get_pgvector_location_store(session_factory: sessionmaker[Session]) -> LocationStore:
    return PgVectorLocationStore(session_factory)
