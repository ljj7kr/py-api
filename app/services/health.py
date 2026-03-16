from sqlalchemy.orm import Session

from app.repositories.health import HealthRepository
from app.schemas.health import HealthResponse


class HealthService:
    def __init__(self, db: Session) -> None:
        self.health_repository = HealthRepository(db)

    def get_health(self) -> HealthResponse:
        database_status = "up" if self.health_repository.is_database_up() else "down"
        return HealthResponse(status="ok", database=database_status)
