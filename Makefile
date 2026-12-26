UV ?= uv
BACKEND = cd backend && $(UV) run --offline --frozen

.PHONY: test check ci up down build logs shell-backend

test:
	$(BACKEND) pytest

check:
	$(BACKEND) ruff check app tests
	$(BACKEND) mypy app

ci: test check

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

shell-backend:
	docker compose exec backend /bin/bash

.PHONY: eval-smoke
eval-smoke:
	$(BACKEND) python -m app.research.smoke

.PHONY: eval-offline
eval-offline:
	$(BACKEND) python -m app.research.experiment --split held_out
