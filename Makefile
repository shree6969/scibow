.PHONY: install-backend install-frontend run-backend run-frontend test flake8

install-backend:
	cd backend && poetry install

install-frontend:
	cd frontend && npm install

run-backend:
	cd backend && PYTHONPATH=.. poetry run uvicorn backend.main:app --reload --port 8000

run-frontend:
	cd frontend && npm run dev

test:
	cd backend && poetry run pytest

flake8:
	cd backend && poetry run flake8 backend/ --max-line-length=180 --extend-ignore=E203,W503

install-all: install-backend install-frontend


