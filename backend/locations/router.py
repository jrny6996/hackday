from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from locations.deps import get_location_store
from locations.protocol import LocationRecord, LocationStore
from models import LOCATION_EMBEDDING_DIM
from pydantic import BaseModel, Field
from security import require_bearer_user

router = APIRouter(tags=["locations"])


class NearestRequest(BaseModel):
    query: list[float] = Field(min_length=1, description="Query embedding (same dim as stored vectors)")
    limit: int = Field(default=5, ge=1, le=50)


@router.get("/api/locations", response_model=list[LocationRecord])
def list_locations(
    _auth: Annotated[dict, Depends(require_bearer_user)],
    store: Annotated[LocationStore, Depends(get_location_store)],
) -> list[LocationRecord]:
    return store.list_locations()


@router.post("/api/locations/nearest", response_model=list[LocationRecord])
def nearest_locations(
    _auth: Annotated[dict, Depends(require_bearer_user)],
    body: NearestRequest,
    store: Annotated[LocationStore, Depends(get_location_store)],
) -> list[LocationRecord]:
    if len(body.query) != LOCATION_EMBEDDING_DIM:
        raise HTTPException(
            status_code=400,
            detail=f"query must have length {LOCATION_EMBEDDING_DIM}, got {len(body.query)}",
        )
    return store.nearest(body.query, limit=body.limit)
