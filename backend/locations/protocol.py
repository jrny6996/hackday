from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field


class LocationRecord(BaseModel):
    id: int
    name: str
    embedding: list[float] = Field(description="Embedding vector (same dim as DB / mock)")


@runtime_checkable
class LocationStore(Protocol):
    """Swap implementations via env or DI without changing route handlers."""

    def list_locations(self) -> list[LocationRecord]:
        """Return stored locations (includes embedding for this boilerplate)."""

    def nearest(self, query_embedding: list[float], *, limit: int = 5) -> list[LocationRecord]:
        """Nearest neighbors by pgvector L2 distance (mock uses same metric in Python)."""
