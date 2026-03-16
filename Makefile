run:
	uv run uvicorn app.main:app --no-access-log --host "$$(uv run python -c 'from app.core.config import settings; print(settings.app_host)')" --port "$$(uv run python -c 'from app.core.config import settings; print(settings.app_port)')"

dev:
	uv run uvicorn app.main:app --reload --no-access-log --host "$$(uv run python -c 'from app.core.config import settings; print(settings.app_host)')" --port "$$(uv run python -c 'from app.core.config import settings; print(settings.app_port)')"

db-up:
	docker compose up -d mysql

db-down:
	docker compose down

db-logs:
	docker compose logs -f mysql

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run ruff check . --fix

typecheck:
	uv run pyright
