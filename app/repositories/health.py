from sqlalchemy import text
from sqlalchemy.orm import Session


class HealthRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def is_database_up(self) -> bool:
        try:
            self.db.execute(text("SELECT 1"))
        except Exception:
            return False
        return True
