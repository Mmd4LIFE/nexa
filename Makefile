.PHONY: up down logs test migrate

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f api web

test:
	cd backend && python -m pytest -q

migrate:
	docker compose exec api alembic upgrade head

prod:
	docker compose -f docker-compose.prod.yml --env-file .env up --build -d
