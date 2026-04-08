import os

from sqlalchemy.orm import sessionmaker

from database import SessionLocal

from locations.mock_store import get_mock_location_store
from locations.pgvector_store import get_pgvector_location_store
from locations.protocol import LocationStore


def get_location_store() -> LocationStore:
    """
    Composition root: pick implementation without touching route code.

    LOCATION_STORE=mock   -> in-memory vectors
    LOCATION_STORE=pgvector (default) -> Postgres + pgvector column
    """
    mode = os.getenv("LOCATION_STORE", "pgvector").lower()
    if mode == "mock":
        return get_mock_location_store()
    if mode == "pgvector":
        return get_pgvector_location_store(SessionLocal)
    raise RuntimeError(f"Unknown LOCATION_STORE={mode!r}; use 'mock' or 'pgvector'")
