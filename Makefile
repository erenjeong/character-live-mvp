.PHONY: help setup install run dev test lint format clean docker-up docker-down

# Default target
.DEFAULT_GOAL := help

# Help command
help:
	@echo "Character Live MVP - Development Commands"
	@echo "========================================"
	@echo "setup      - Initial project setup"
	@echo "install    - Install/update dependencies"
	@echo "run        - Run the application"
	@echo "dev        - Run in development mode with auto-reload"
	@echo "test       - Run tests"
	@echo "lint       - Run linting checks"
	@echo "format     - Format code with black"
	@echo "clean      - Clean temporary files"
	@echo "docker-up  - Start Docker services (MongoDB, Redis)"
	@echo "docker-down- Stop Docker services"

# Initial setup
setup:
	@echo "Setting up development environment..."
	@uv run python scripts/setup.py

# Install dependencies
install:
	@echo "Installing dependencies..."
	@uv sync --all-extras

# Run application
run:
	@echo "Starting application..."
	@uv run python main.py

# Development mode
dev:
	@echo "Starting in development mode..."
	@uv run python main.py

# Run tests
test:
	@echo "Running tests..."
	@uv run pytest tests/ -v

# Lint code
lint:
	@echo "Running linters..."
	@uv run ruff check src/ tests/
	@uv run mypy src/

# Format code
format:
	@echo "Formatting code..."
	@uv run black src/ tests/
	@uv run ruff check --fix src/ tests/

# Clean temporary files
clean:
	@echo "Cleaning temporary files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type f -name ".coverage" -delete 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

# Docker commands
docker-up:
	@echo "Starting Docker services..."
	@docker-compose up -d
	@echo "MongoDB: localhost:27017"
	@echo "Redis: localhost:6379"
	@echo "Redis Commander: localhost:8081"

docker-down:
	@echo "Stopping Docker services..."
	@docker-compose down

# Create .env from example
env:
	@cp .env.example .env
	@echo "Created .env file. Please update with your credentials."