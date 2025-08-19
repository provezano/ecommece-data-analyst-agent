# Climate Risk Crew - Multi-purpose Container
FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    CREWAI_DISABLE_TELEMETRY=true \
    CREWAI_TELEMETRY_OPT_OUT=true \
    OTEL_SDK_DISABLED=true \
    CI=true \
    NON_INTERACTIVE=false

# Set working directory
WORKDIR /app

# Install dependencies with cache optimization
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --compile-bytecode

# Copy project files in stages for better caching
COPY pyproject.toml uv.lock ./
COPY src/ ./src/
COPY knowledge/ ./knowledge/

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

# Default entrypoint - can be overridden
ENTRYPOINT ["uv", "run", "src/climate_risk_crew/main.py"]
CMD ["run_query", "What country has the highest current climate risk?"]
