run:
	uv run main.py
	
ruff import:
	ruff check . --select F401 --fix