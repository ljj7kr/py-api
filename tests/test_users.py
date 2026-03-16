from collections.abc import Generator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, class_=Session)


def get_test_db() -> Generator[Session]:
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_유저를_생성하고_단건_조회한다():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db

    try:
        with TestClient(app) as client:
            created_response = client.post(
                "/api/v1/users",
                json={"name": "홍길동", "email": "hong@example.com"},
            )
            user_id = created_response.json()["id"]
            get_response = client.get(f"/api/v1/users/{user_id}")
    finally:
        app.dependency_overrides.clear()

    assert created_response.status_code == 201
    assert created_response.json()["name"] == "홍길동"
    assert get_response.status_code == 200
    assert get_response.json()["email"] == "hong@example.com"


def test_유저_목록을_페이지네이션으로_조회한다():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db

    try:
        with TestClient(app) as client:
            for index in range(3):
                client.post(
                    "/api/v1/users",
                    json={
                        "name": f"사용자 {index + 1}",
                        "email": f"user{index + 1}@example.com",
                    },
                )
            response = client.get("/api/v1/users?page=2&size=2")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["pagination"] == {
        "page": 2,
        "size": 2,
        "total_elements": 3,
        "total_pages": 2,
        "has_next": False,
        "has_previous": True,
    }
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["email"] == "user3@example.com"


def test_유저를_수정한다():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db

    try:
        with TestClient(app) as client:
            created_response = client.post(
                "/api/v1/users",
                json={"name": "홍길동", "email": "hong@example.com"},
            )
            user_id = created_response.json()["id"]
            response = client.put(
                f"/api/v1/users/{user_id}",
                json={"name": "임꺽정", "email": "lim@example.com"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["name"] == "임꺽정"
    assert response.json()["email"] == "lim@example.com"


def test_유저를_삭제한다():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db

    try:
        with TestClient(app) as client:
            created_response = client.post(
                "/api/v1/users",
                json={"name": "홍길동", "email": "hong@example.com"},
            )
            user_id = created_response.json()["id"]
            delete_response = client.delete(f"/api/v1/users/{user_id}")
            get_response = client.get(f"/api/v1/users/{user_id}")
    finally:
        app.dependency_overrides.clear()

    assert delete_response.status_code == 204
    assert get_response.status_code == 404
    assert get_response.json()["code"] == "USER_NOT_FOUND"


def test_중복된_이메일로_유저를_생성할_수_없다():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db

    try:
        with TestClient(app) as client:
            client.post(
                "/api/v1/users",
                json={"name": "홍길동", "email": "hong@example.com"},
            )
            response = client.post(
                "/api/v1/users",
                json={"name": "임꺽정", "email": "hong@example.com"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.json()["code"] == "USER_EMAIL_CONFLICT"


def test_잘못된_이메일이면_422를_반환한다():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/users",
                json={"name": "홍길동", "email": "test1"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert response.json()["details"][0]["loc"] == ["body", "email"]
