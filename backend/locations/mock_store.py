"""In-memory locations + vectors — swap in via LOCATION_STORE=mock."""

from models import LOCATION_EMBEDDING_DIM

from locations.protocol import LocationRecord, LocationStore

# Fixed mock data (same dimension as models.LOCATION_EMBEDDING_DIM)
_MOCK_ROWS: list[LocationRecord] = [
    LocationRecord(id=1, name="Mock — North Plaza", embedding=[0.90, 0.04, 0.02, 0.01]),
    LocationRecord(id=2, name="Mock — River Walk", embedding=[0.05, 0.92, 0.01, 0.02]),
    LocationRecord(id=3, name="Mock — Tech Campus", embedding=[0.10, 0.10, 0.75, 0.05]),
]


def _l2(a: list[float], b: list[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) ** 0.5


class MockLocationStore:
    """No database; useful for fast tests and offline dev."""

    def list_locations(self) -> list[LocationRecord]:
        return list(_MOCK_ROWS)

    def nearest(self, query_embedding: list[float], *, limit: int = 5) -> list[LocationRecord]:
        if len(query_embedding) != LOCATION_EMBEDDING_DIM:
            raise ValueError(
                f"query_embedding must have length {LOCATION_EMBEDDING_DIM}, got {len(query_embedding)}"
            )
        ranked = sorted(_MOCK_ROWS, key=lambda row: _l2(query_embedding, row.embedding))
        return ranked[:limit]


def get_mock_location_store() -> LocationStore:
    return MockLocationStore()
