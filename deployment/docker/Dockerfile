# Ecommerce Analytics Crew - Multi-purpose Container with Streamlit UI
FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    CREWAI_DISABLE_TELEMETRY=true \
    CREWAI_TELEMETRY_OPT_OUT=true \
    OTEL_SDK_DISABLED=true \
    CI=true \
    NON_INTERACTIVE=false \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_SERVER_HEADLESS=true

# Set working directory
WORKDIR /app

# Install system dependencies for healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install dependencies with cache optimization
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --compile-bytecode

# Copy project files in stages for better caching
COPY pyproject.toml uv.lock ./
COPY src/ ./src/
COPY knowledge/ ./knowledge/
COPY data/ ./data/

# Install project with timeout and retry logic
RUN --mount=type=cache,target=/root/.cache/uv \
    timeout 300 uv sync --locked --compile-bytecode --no-dev || \
    (echo "First attempt failed, retrying..." && sleep 5 && uv sync --locked --compile-bytecode --no-dev)

# Create outputs directory structure and non-root user
RUN mkdir -p /app/outputs/results /app/outputs/charts && \
    groupadd -r appuser && useradd -r -g appuser appuser -m && \
    chown -R appuser:appuser /app && \
    chmod 755 /app/outputs /app/outputs/charts /app/outputs/results && \
    mkdir -p /home/appuser/.cache && chown -R appuser:appuser /home/appuser/.cache

USER appuser

# Expose Streamlit port
EXPOSE 8501

# Create a flexible entrypoint script
RUN echo '#!/bin/bash\n\
case "$1" in\n\
    "streamlit")\n\
        echo "🌐 Starting Streamlit Dashboard..."\n\
        exec uv run streamlit run src/ecommerce_analytics_crew/streamlit_app.py --server.port=8501 --server.address=0.0.0.0 --browser.gatherUsageStats=false --server.headless=true\n\
        ;;\n\
    "chatbot")\n\
        echo "🤖 Starting Interactive Chatbot (Async Mode)..."\n\
        exec uv run src/ecommerce_analytics_crew/main.py chatbot\n\
        ;;\n\
    "chatbot-sync")\n\
        echo "🤖 Starting Interactive Chatbot (Sync Mode)..."\n\
        # Note: Implementing sync chatbot mode in main.py if needed\n\
        exec uv run src/ecommerce_analytics_crew/main.py chatbot\n\
        ;;\n\
    "run_query_async")\n\
        echo "⚡ Running Async Query: $2"\n\
        exec uv run src/ecommerce_analytics_crew/main.py run_query_async "$2"\n\
        ;;\n\
    "run_all_async")\n\
        echo "⚡ Running All Questions Async..."\n\
        exec uv run src/ecommerce_analytics_crew/main.py run_all_async\n\
        ;;\n\
    "run_all_async_concurrent")\n\
        echo "🚀 Running All Questions Concurrently..."\n\
        exec uv run src/ecommerce_analytics_crew/main.py run_all_async_concurrent\n\
        ;;\n\
    *)\n\
        echo "⚡ Running with async processing: $@"\n\
        exec uv run src/ecommerce_analytics_crew/main.py "$@"\n\
        ;;\n\
esac' > /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Set the entrypoint
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["run_query_async", "What product category has the highest current sales performance?"]
