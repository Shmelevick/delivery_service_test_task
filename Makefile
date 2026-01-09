.PHONY: up down start stop run-all stop-all worker beat flower api

up:
	docker-compose up --build -d

stop:
	docker-compose stop

start:
	docker-compose start

down:
	docker-compose down


# Тесты

.PHONY: test test-unit test-integration

# Запуск всех тестов
test: test-unit test-integration

# Только юниты
test-unit:
	uv run pytest tests/unit

# Только интеграционные
test-integration:
	uv run pytest tests/intergration

# Запуск тестов с подробным выводом и без захвата логов (удобно для отладки)
test-debug:
	uv run pytest -s -v tests/


ruff import:
	ruff check . --select F401 --fix



# ⚠️ Для разработки (без Docker)
# Отдельные команды
worker:
	uv run celery -A app.worker.celery_app worker --loglevel=info

beat:
	uv run celery -A app.worker.celery_app beat --loglevel=info

flower:
	uv run celery -A app.worker.celery_app flower

run:
	uv run main.py

# Запуск всего проекта одновременно
run-all:
	@echo "Starting everything... Press Ctrl+C to stop."
	@# trap 'kill 0' EXIT позволяет убить все фоновые процессы при выходе
	( \
		trap 'kill 0' SIGINT; \
		make worker & \
		make beat & \
		make flower & \
		make run & \
		wait \
	)

# Очистка зависших процессов
stop-all:
	@echo "Stopping all services..."
	-pkill -f "celery"
	-pkill -f "main.py"
	-fuser -k 8000/tcp
	-fuser -k 5555/tcp
