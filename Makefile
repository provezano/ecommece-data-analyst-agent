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
	@echo "  make docker-build           - Build Docker image"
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
	$(UV_RUN) $(PYTHON_MODULE) run_query "$(Q)"

.PHONY: all
all:
	@echo "📊 Running all questions and creating submission..."
	$(UV_RUN) $(PYTHON_MODULE) run_all

# Docker commands
.PHONY: docker-build
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t climate-risk -f deployment/docker/Dockerfile .

.PHONY: chatbot
chatbot: docker-build
	@echo "🤖 Starting interactive Docker chatbot..."
	@echo "💡 Type 'help' for example questions, 'quit' to exit"
	docker run --rm -it --env-file deployment/docker/.env.docker climate-risk chatbot