.PHONY: start litellm app stop status db tables logs init-db init-test-db reset-db

init-db:
	PYTHONPATH=src uv run src/db/initialize_db.py

init-test-db:
	docker compose exec db createdb -U postgres lobbytracker_test
	uv run --directory src python -m db.initialize_test_db
	uv run --directory src python -m populate_test_data

reset-db:
	docker compose exec db psql -U postgres -d lobbytracker -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;'
	PYTHONPATH=src uv run src/db/initialize_db.py
	uv run python scripts/import_documents.py
	uv run python scripts/import_concepts.py
	uv run python scripts/import_goldenstandard.py

start:
	docker compose up -d --build

litellm-keys:
	uv run python scripts/generate_litellm_keys.py

litellm:
	docker compose -f ./litellm-gateway/docker-compose.quickstart.yml up -d
	curl --fail --silent --show-error --retry 30 --retry-connrefused --retry-delay 2 --retry-max-time 90 http://localhost:4000/health/readiness

data:
	uv run python scripts/import_documents.py
	uv run python scripts/import_concepts.py
	uv run python scripts/import_goldenstandard.py

app:
	uv run src/index.py

stop:
	docker compose down

status:
	docker compose ps

db:
	docker compose exec db psql -U postgres -d lobbytracker

tables:
	docker compose exec db psql -U postgres -d lobbytracker -c '\dt'

logs:
	docker compose logs backend

tests:
	uv run pytest src

coverage:
	uv run coverage run -m pytest src
	uv run coverage report

pylint:
	uv run pylint src

autofix:
	uv run ruff check --fix .
	uv run ruff format .
