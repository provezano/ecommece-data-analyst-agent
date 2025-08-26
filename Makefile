# Ecommerce Analytics Crew Makefile
# Simple commands for running the ecommerce data analysis app with async support

# Variables
PYTHON_MODULE = src/ecommerce_analytics_crew/main.py
STREAMLIT_MODULE = src/ecommerce_analytics_crew/streamlit_app.py
UV_RUN = uv run
STREAMLIT_PORT = 8501

# Default target
.PHONY: help
help:
	@echo "Ecommerce Analytics Crew - Available Commands"
	@echo "=========================================="
	@echo ""
	@echo "UI Commands (Recommended):"
	@echo "  make ui                     - Start Streamlit web dashboard (async)"
	@echo "  make ui-docker              - Start Streamlit dashboard in Docker"
	@echo ""
	@echo "Async Commands (Default):"
	@echo "  make query Q=\"your question\" - Run async query locally (fastest)"
	@echo "  make all-concurrent         - Run all questions concurrently (fastest)"
	@echo ""
	@echo "Chat Commands:"
	@echo "  make chatbot                - Start interactive Docker chatbot (async)"
	@echo ""
	@echo "Testing Commands:"
	@echo "  make test                   - Run all tests"
	@echo "  make test-cov               - Run tests with coverage report"
	@echo ""
	@echo "Docker Commands:"
	@echo "  make docker-build           - Build Docker image (normal)"
	@echo "  make docker-query Q=\"question\" - Run single query in Docker container"
	@echo "  make docker-compose-ui      - Start Streamlit dashboard with docker-compose"
	@echo "  make docker-compose-query Q=\"question\" - Run single query with docker-compose"
	@echo "  make docker-compose-batch   - Run batch processing with docker-compose (fastest)"
	@echo "  make docker-compose-down    - Stop all docker-compose services"
	@echo ""
	@echo "Examples:"
	@echo "  make ui                     # Start web dashboard (recommended)"
	@echo "  make query Q=\"What product category has the highest sales performance?\""
	@echo "  make all-concurrent         # Fastest batch processing"
	@echo "  make chatbot                # Interactive chat mode"

# UI Commands (Recommended)
.PHONY: ui
ui:
	@echo "Starting Streamlit Web Dashboard..."
	@echo "Dashboard will open at http://localhost:$(STREAMLIT_PORT)"
	@echo "Using async processing for optimal performance"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	@echo "Press Ctrl+C to stop the server"
	$(UV_RUN) streamlit run $(STREAMLIT_MODULE) --server.port=$(STREAMLIT_PORT) --server.address=localhost --browser.gatherUsageStats=false

.PHONY: ui-docker
ui-docker: docker-build
	@echo "Starting Streamlit Dashboard in Docker..."
	@echo "Dashboard will be available at http://localhost:$(STREAMLIT_PORT)"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	@echo "Press Ctrl+C to stop the container"
	docker run --rm -it --env-file deployment/docker/.env.docker -v "$(CURDIR)/outputs:/app/outputs" -p $(STREAMLIT_PORT):$(STREAMLIT_PORT) ecommerce-analytics streamlit

# Async Commands (Default)
.PHONY: query
query:
ifndef Q
	@echo "Error: Please provide a query using Q=\"your question\""
	@echo "Example: make query Q=\"What product category has the highest sales performance?\""
	@exit 1
endif
	@echo "Running async query locally: $(Q)"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	$(UV_RUN) $(PYTHON_MODULE) run_query_async "$(Q)"

.PHONY: all-concurrent
all-concurrent:
	@echo "Running all questions concurrently (fastest mode)..."
	@echo "Charts will be saved to ./outputs/charts/ directory"
	$(UV_RUN) $(PYTHON_MODULE) run_all_async_concurrent

# Testing commands
.PHONY: test
test:
	@echo "Running all tests..."
	$(UV_RUN) pytest

.PHONY: test-cov
test-cov:
	@echo "Running tests with coverage..."
	$(UV_RUN) pytest --cov=src/ecommerce_analytics_crew --cov-report=term-missing --cov-report=html

# Chat Commands
.PHONY: chatbot
chatbot: docker-build
	@echo "Starting interactive async Docker chatbot..."
	@echo "Using async processing for optimal performance"
	@echo "Type 'help' for example questions, 'quit' to exit"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	@echo "Reports will be saved to ./outputs/results/ directory"
	docker run --rm -it --env-file deployment/docker/.env.docker -v "$(CURDIR)/outputs:/app/outputs" ecommerce-analytics chatbot

# Docker commands
.PHONY: docker-build
docker-build:
	@echo "Building Docker image with Streamlit and async support..."
	docker build -t ecommerce-analytics -f deployment/docker/Dockerfile . --progress=plain

.PHONY: docker-query
docker-query: docker-build
ifndef Q
	@echo "Error: Please provide a query using Q=\"your question\""
	@echo "Example: make docker-query Q=\"What product category has the highest sales performance?\""
	@exit 1
endif
	@echo "Running async query in Docker container: $(Q)"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	docker run --rm --env-file deployment/docker/.env.docker -v "$(CURDIR)/outputs:/app/outputs" ecommerce-analytics run_query_async "$(Q)"

.PHONY: docker-compose-ui
docker-compose-ui:
	@echo "Starting Streamlit Dashboard with Docker Compose..."
	@echo "Dashboard will be available at http://localhost:8501"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	@echo "Press Ctrl+C to stop all services"
	cd deployment/docker && docker-compose up --build ecommerce-analytics-ui

.PHONY: docker-compose-query
docker-compose-query:
ifndef Q
	@echo "Error: Please provide a query using Q=\"your question\""
	@echo "Example: make docker-compose-query Q=\"What product category has the highest sales performance?\""
	@exit 1
endif
	@echo "Running async query with Docker Compose: $(Q)"
	@echo "Charts will be saved to ./outputs/charts/ directory"
	cd deployment/docker && docker-compose run --rm ecommerce-analytics-custom-query run_query_async "$(Q)"

.PHONY: docker-compose-batch
docker-compose-batch:
	@echo "Running concurrent batch processing with Docker Compose..."
	@echo "Charts will be saved to ./outputs/charts/ directory"
	@echo "Reports will be saved to ./outputs/results/ directory"
	cd deployment/docker && docker-compose up --build ecommerce-analytics-batch-concurrent

.PHONY: docker-compose-down
docker-compose-down:
	@echo "Stopping all Docker Compose services..."
	cd deployment/docker && docker-compose down