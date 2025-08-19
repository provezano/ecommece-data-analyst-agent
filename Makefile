# Climate Risk Crew Makefile
# Simple commands for running the climate risk analysis app

# Variables
PYTHON_MODULE = src/climate_risk_crew/main.py
UV_RUN = uv run

# Default target
.PHONY: help
help:
	@echo "🌡️  Climate Risk Crew - Available Commands"
	@echo "=========================================="
	@echo ""
	@echo "📋 Local Commands:"
	@echo "  make query Q=\"your question\" - Run query locally"
	@echo "  make all                    - Run all questions & create submission"
	@echo ""
	@echo "🤖 Docker Commands:"
	@echo "  make chatbot                - Start interactive Docker chatbot"
	@echo "  make docker-build           - Build Docker image (normal)"
	@echo "  make docker-build-simple    - Build Docker image (no cache, troubleshooting)"
	@echo "  make test-volumes           - Test Docker volume write access"
	@echo "  make extract-charts         - Extract charts from existing container"
	@echo ""
	@echo "📝 Examples:"
	@echo "  make query Q=\"What country has the highest climate risk?\""
	@echo "  make chatbot"
	@echo "  make all"

# Local execution commands
.PHONY: query
query:
ifndef Q
	@echo "❌ Error: Please provide a query using Q=\"your question\""
	@echo "Example: make query Q=\"What country has the highest climate risk?\""
	@exit 1
endif
	@echo "🔍 Running query locally: $(Q)"
	@echo "📊 Charts will be saved to ./outputs/charts/ directory"
	$(UV_RUN) $(PYTHON_MODULE) run_query "$(Q)"

.PHONY: all
all:
	@echo "📊 Running all questions and creating submission..."
	@echo "📊 Charts will be saved to ./outputs/charts/ directory"
	$(UV_RUN) $(PYTHON_MODULE) run_all

# Docker commands
.PHONY: docker-build
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t climate-risk -f deployment/docker/Dockerfile . --progress=plain

.PHONY: docker-build-simple
docker-build-simple:
	@echo "🐳 Building Docker image (simple mode)..."
	docker build -t climate-risk -f deployment/docker/Dockerfile . --no-cache --progress=plain

.PHONY: chatbot
chatbot: docker-build
	@echo "🤖 Starting interactive Docker chatbot..."
	@echo "💡 Type 'help' for example questions, 'quit' to exit"
	@echo "📊 Charts will be saved to ./outputs/charts/ directory"
	@echo "📄 Reports will be saved to ./outputs/results/ directory"
	docker run --rm -it --env-file deployment/docker/.env.docker -v "$(CURDIR)/outputs:/app/outputs" climate-risk chatbot

.PHONY: test-volumes
test-volumes: docker-build
	@echo "🧪 Testing Docker volume write access..."
	@echo "📂 Ensuring directories exist..."
	@mkdir outputs 2>nul || echo Outputs directory exists
	@mkdir outputs\charts 2>nul || echo Charts directory exists
	@mkdir outputs\results 2>nul || echo Results directory exists
	@echo "🐳 Testing volume mount and write permissions..."
	docker run --rm --env-file deployment/docker/.env.docker -v "$(CURDIR)/outputs:/app/outputs:rw" climate-risk run_query "Test volume write access"
	@echo "✅ Volume test completed!"

.PHONY: extract-charts
extract-charts:
	@echo "📊 Extracting outputs from Docker container..."
	@echo "🔍 Looking for running containers..."
	@if docker ps -q --filter "ancestor=climate-risk" | head -1 > /dev/null 2>&1; then \
		CONTAINER_ID=$$(docker ps -q --filter "ancestor=climate-risk" | head -1); \
		echo "📦 Found container: $$CONTAINER_ID"; \
		echo "📂 Creating local outputs directory..."; \
		mkdir -p ./outputs; \
		echo "📥 Copying outputs from container..."; \
		docker cp $$CONTAINER_ID:/app/outputs/. ./outputs/; \
		echo "✅ Outputs extracted to ./outputs/ directory"; \
		echo "🖼️  You can now view the charts in ./outputs/charts/"; \
		echo "📄 You can now view the reports in ./outputs/results/"; \
	else \
		echo "❌ No running climate-risk containers found."; \
		echo "💡 Run 'make chatbot' first, then in another terminal run 'make extract-charts'"; \
	fi