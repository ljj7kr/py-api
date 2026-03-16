from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.health import HealthResponse
from app.services.health import HealthService

router = APIRouter()
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/health", summary="Health Check", response_model=HealthResponse)
def health(db: DbSession) -> HealthResponse:
    service = HealthService(db)
    return service.get_health()
