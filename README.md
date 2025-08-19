# Climate Risk Chatbot

A conversational AI chatbot powered by CrewAI for agricultural climate risk analysis. It processes data from internal APIs to answer complex questions about global commodity crop risk, providing insights on climate volatility and production forecasts.

## 🚀 Quick Start

### Option 1: Docker (Recommended)

**Interactive Chatbot Mode:**
```bash
# Build and start the interactive chatbot
make chatbot

# Or manually:
docker build -t climate-risk -f deployment/docker/Dockerfile .
docker run --rm -it --env-file deployment/docker/.env.docker climate-risk chatbot
```

**Single Query:**
```bash
docker run --rm --env-file deployment/docker/.env.docker climate-risk run_query "What country has the highest climate risk?"
```

### Option 2: Local with uv

**Prerequisites:**
- Python 3.10-3.13
- [uv package manager](https://docs.astral.sh/uv/getting-started/installation/)

**Installation:**
```bash
# Install dependencies
uv sync

# Interactive query mode
uv run src/climate_risk_crew/main.py chatbot

# Single query
uv run src/climate_risk_crew/main.py run_query "What country has the highest climate risk?"

# Using Makefile shortcuts
make query Q="What country has the highest climate risk?"
```

## 🤖 Usage Modes

### 1. Interactive Chatbot (Primary)
Start a conversational session where you can ask multiple questions:

```bash
# Docker
make chatbot

# Local
uv run src/climate_risk_crew/main.py chatbot
```

**Features:**
- ✅ Real-time conversation with the Climate Risk Crew
- ✅ Multiple questions in one session
- ✅ Type `help` for example questions
- ✅ Type `quit`, `exit`, or `bye` to end
- ✅ Clean interface without debug logs

### 2. Single Query Mode
Ask one specific question:

```bash
# Docker
docker run --rm --env-file deployment/docker/.env.docker climate-risk run_query "Your question here"

# Local
uv run src/climate_risk_crew/main.py run_query "Your question here"
make query Q="Your question here"
```

### 3. Batch Processing
Generate comprehensive analysis for all predefined questions:

```bash
# Docker
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/results:/app/results climate-risk run_all

# Local
uv run src/climate_risk_crew/main.py run_all
make all
```

## 📝 Example Questions

- "What country has the highest current climate risk?"
- "How does Brazil's 2025 climate risk compare to its 10-year average?"
- "What regions are showing spikes in upcoming seasonal climate risk?"
- "What is the relationship between yield rating and risk category?"
- "Which countries have the lowest historical climate risk?"

## 🛠️ Development

**Project Structure:**
```
climate_risk_crew/
├── src/climate_risk_crew/
│   ├── config/              # Agent and task configurations
│   ├── tools/               # Climate risk analysis tools
│   ├── crew.py             # CrewAI setup
│   └── main.py             # Entry point
├── deployment/docker/       # Docker configuration
├── knowledge/              # User preferences
└── tests/                  # Test files
```

**Available Commands:**
```bash
# Local development
uv run src/climate_risk_crew/main.py chatbot     # Interactive mode
uv run src/climate_risk_crew/main.py run_query   # Single query
uv run src/climate_risk_crew/main.py run_all     # Batch processing

# Docker
docker build -t climate-risk -f deployment/docker/Dockerfile .
docker run --rm -it climate-risk chatbot         # Interactive
docker run --rm climate-risk run_query "..."     # Single query

# Makefile shortcuts
make help           # Show all available commands
make chatbot        # Docker interactive mode
make query Q="..."  # Local single query
make all            # Local batch processing
```

## 📊 Output

- **Interactive Mode:** Real-time conversation in terminal
- **Single Query:** Direct answer output
- **Batch Mode:** Comprehensive results saved to `./results/` directory with:
  - Individual question folders with answers and metadata
  - JSON summary of all results
  - Markdown submission report

## 🔧 Configuration

### Environment Variables

The chatbot requires the following environment variables to function properly:

**Required:**
- `OPENAI_API_KEY` - Your OpenAI API key for LLM integration
- `MODEL` - The OpenAI model to use (e.g., `gpt-4`, `gpt-3.5-turbo`)

**Optional:**
- `CREWAI_DISABLE_TELEMETRY` - Set to `true` to disable CrewAI telemetry (default: `true`)
- `CREWAI_TELEMETRY_OPT_OUT` - Set to `true` to opt out of telemetry (default: `true`)

### Setting Up Environment Variables

**For Docker:**
Create a `.env.docker` file in the `deployment/docker/` directory:
```bash
OPENAI_API_KEY=your_openai_api_key_here
MODEL=gpt-4
CREWAI_DISABLE_TELEMETRY=true
CREWAI_TELEMETRY_OPT_OUT=true
```

**For Local Development (uv):**
Create a `.env` file in the project root or set environment variables:
```bash
# Option 1: Create .env file
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
echo "MODEL=gpt-4" >> .env

# Option 2: Export in terminal
export OPENAI_API_KEY=your_openai_api_key_here
export MODEL=gpt-4
```

The chatbot uses CrewAI with custom climate risk analysis tools that integrate with internal APIs to provide accurate, data-driven insights about agricultural climate risks worldwide.