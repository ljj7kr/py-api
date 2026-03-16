# Py API

Python API 템플릿

## 주요 기술 스택

- Python 3.13.x
- FastAPI 0.135.1
- Uvicorn 0.41.0
- Pydantic 2.12.x
- SQLAlchemy 2.0.48
- Alembic 1.18.4
- MySQL
- httpx 0.28.1
- pytest 9.0.2
- Ruff
- uv
- Pyright

## 실행 포트

- `8080`

## 빠른 시작

### 1. MySQL 실행

```sh
make db-up
```

또는

```sh
docker compose up -d mysql
```

초기 실행 시 `docker/mysql/init/*.sql` 이 자동 적용돼서 테이블이 생성된다

### 2. 환경 변수 확인

기본 개발용 설정 예시는 .env.example 에 들어있다

```env
APP_HOST=127.0.0.1
APP_PORT=8080
DATABASE_URL=mysql+pymysql://app:app@127.0.0.1:3306/app?charset=utf8mb4
OPENAPI_SERVERS=[{"url":"http://127.0.0.1:8080","description":"local"}]
```

필요하면 `.env.example` 을 기준으로 `.env` 를 만들어 사용하면 된다

### 3. 서버 실행

```sh
make run
```

개발용 자동 리로드 실행

```sh
make dev
```

직접 실행

```sh
uv run uvicorn app.main:app --host 127.0.0.1 --port 8080
```

## Swagger

- UI: [http://localhost:8080/docs](http://localhost:8080/docs)
- ReDoc: [http://localhost:8080/redoc](http://localhost:8080/redoc)
- OpenAPI JSON: [http://localhost:8080/openapi.json](http://localhost:8080/openapi.json)

## 주요 API

- `GET /`
- `GET /api/v1/health`
- `GET /api/v1/users?page=1&size=20`
- `POST /api/v1/users`
- `GET /api/v1/users/{user_id}`
- `PUT /api/v1/users/{user_id}`
- `DELETE /api/v1/users/{user_id}`

### 목록 조회 응답 예시

```json
{
  "items": [
    {
      "id": 1,
      "name": "홍길동",
      "email": "hong@example.com",
      "created_at": "2026-03-12T10:00:00"
    }
  ],
  "pagination": {
    "page": 1,
    "size": 20,
    "total_elements": 1,
    "total_pages": 1,
    "has_next": false,
    "has_previous": false
  }
}
```

### 에러 응답 예시

```json
{
  "code": "VALIDATION_ERROR",
  "message": "요청 값이 올바르지 않습니다",
  "details": [
    {
      "loc": ["body", "email"],
      "msg": "Value error, 올바른 이메일 형식이 아닙니다",
      "type": "value_error"
    }
  ]
}
```

## 데이터베이스

기본 `users` 테이블은 아래 구조를 기준으로 사용한다

```sql
CREATE TABLE users
(
    id         BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(50)  NOT NULL,
    email      VARCHAR(255) NOT NULL UNIQUE,
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

관련 파일

- 모델: (app/models/user.py)
- 초기화 SQL: (docker/mysql/init/001_create_users.sql)

## 개발 명령

```sh
make test
make lint
make format
make typecheck
```

MySQL 관련 명령

```sh
make db-up
make db-logs
make db-down
```

## 디렉터리 구조

```text
app/api/v1/endpoints   API 엔드포인트
app/core               설정, 로깅, 예외 처리
app/db                 SQLAlchemy engine, session, base
app/models             SQLAlchemy 모델
app/repositories       DB 접근 계층
app/schemas            요청, 응답 스키마
app/services           비즈니스 로직
migrations             Alembic 설정
docker/mysql/init      MySQL 초기화 SQL
tests                  테스트 코드
```

## 테스트

```sh
make test
```

직접 실행

```sh
uv run pytest
```

## 종료

```sh
make db-down
```

볼륨까지 제거하려면

```sh
docker compose down -v
```
