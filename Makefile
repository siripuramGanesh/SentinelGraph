install:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt || (call .venv\Scripts\activate && pip install -r requirements.txt)
run-api:
	. .venv/bin/activate 2>/dev/null || call .venv\Scripts\activate & uvicorn services.api_gateway.app:app --reload --port 8080
compose-up:
	docker compose up -d
compose-down:
	docker compose down -v
lint:
	python -m compileall -q .
