# Используем официальный образ Python с установленным uv
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файлы зависимостей
COPY pyproject.toml uv.lock ./

# Устанавливаем зависимости (без самого проекта для кэширования слоев)
RUN uv sync --frozen --no-install-project --no-dev

# Копируем исходный код
COPY . .

# Устанавливаем проект
RUN uv sync --frozen --no-dev

# Добавляем виртуальное окружение uv в PATH
ENV PATH="/app/.venv/bin:$PATH"

# По умолчанию запускаем приложение
CMD ["python", "main.py"]
