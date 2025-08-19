# Climate Risk Crew - Docker Setup

Interactive CrewAI climate risk chatbot using Docker.

## 🚀 Quick Start

```bash
# Build the Docker image
docker build -t climate-risk -f deployment/docker/Dockerfile .

# Interactive chatbot (PRIMARY - recommended)
docker run --rm -it --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk chatbot

# Single query
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk run_query "What country has the highest climate risk?"

# Generate full submission
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk run_all
```

## 🤖 Interactive Chatbot Mode

The main feature - have a conversation with the Climate Risk Crew:

```bash
docker build -t climate-risk -f deployment/docker/Dockerfile .
docker run --rm -it --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk chatbot
```

**Interactive Features:**
- ✅ **Real-time conversation** - Ask questions and get immediate responses
- ✅ **Multiple questions** - Continue asking in one session
- ✅ **Help system** - Type `help` for example questions
- ✅ **Clean interface** - No debug logs, just clean conversation
- ✅ **Easy exit** - Type `quit`, `exit`, or `bye` to end
- ✅ **Full CrewAI analysis** - Each question gets complete analysis

**Example Interaction:**
```
🌡️  Welcome to Climate Risk Crew Chatbot!
==================================================
Ask me anything about climate risk analysis.
Type 'quit', 'exit', or 'bye' to end the conversation.
Type 'help' to see example questions.
==================================================

🤔 You: What country has the highest climate risk?

🔄 Climate Risk Bot is thinking... (Query #1)
--------------------------------------------------

🤖 Climate Risk Bot:
--------------------
Based on current data analysis, Pakistan shows the highest climate risk...
--------------------------------------------------

🤔 You: How does Brazil compare?

🔄 Climate Risk Bot is thinking... (Query #2)
--------------------------------------------------
...
```

## 🔧 Usage Commands

All commands use the same Docker image built once:

```bash
# Build once
docker build -t climate-risk -f deployment/docker/Dockerfile .

# Interactive chatbot
docker run --rm -it --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk chatbot

# Single query
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk run_query "Your question here"

# Generate complete submission
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/outputs:/app/outputs climate-risk run_all

# Show available commands
docker run --rm climate-risk
```

## 📊 Results

- **Interactive chatbot**: Responses shown in real-time conversation
- **Single queries**: Results displayed in terminal  
- **Batch processing**: Creates comprehensive submission in `./outputs/results/` directory
- **Chart visualizations**: Generated charts saved to `./outputs/charts/` directory (accessible via volume mount)
- **Analysis reports**: `climate_risk_report.md` files saved to `./outputs/results/` directory (accessible via volume mount)

## 📈 Accessing Generated Charts

The data visualization tool creates charts in the `/app/outputs/charts` directory inside the container. To access these charts on your host machine:

1. **Always mount the outputs volume** when running Docker commands:
   ```bash
   -v $(pwd)/outputs:/app/outputs
   ```

2. **Fix permissions if needed**:
   
   **For Windows:**
   ```cmd
   # Create directories with proper access
   mkdir outputs 2>nul
   mkdir outputs\charts 2>nul
   mkdir outputs\results 2>nul
   ```
   
   **For Linux/macOS:**
   ```bash
   # Create outputs directory with proper permissions
   mkdir -p outputs/charts outputs/results
   chmod 755 outputs outputs/charts outputs/results
   
   # If you encounter permission errors, try:
   sudo chown -R $(id -u):$(id -g) outputs
   ```

3. **Charts are organized by session** with UUID-based folders:
   ```
   outputs/
   ├── charts/
   │   ├── a1b2c3d4e5f6/
   │   │   ├── bar_20250119_143022_123.png
   │   │   └── scatter_20250119_143045_456.png
   │   └── f6e5d4c3b2a1/
   │       └── line_20250119_144000_789.png
   └── results/
       └── climate_risk_report.md
   ```

4. **Fallback behavior**: If permission issues persist, charts will be saved directly in the outputs/charts directory with descriptive filenames or in `/tmp` as a last resort.

3. **Example workflow**:
   ```bash
   # Run chatbot with outputs access
   docker run --rm -it --env-file deployment/docker/.env.docker \
     -v $(pwd)/outputs:/app/outputs \
     climate-risk chatbot
   
   # Ask questions that generate visualizations
   🤔 You: Show me a chart of climate risk by country
   
   # Charts are automatically saved to ./outputs/charts/ on your host
   # You can then open them with any image viewer
   ```

4. **Chart types supported**: bar, line, scatter, histogram, box plots, heatmaps

## 📄 Accessing Generated Reports

The CrewAI system generates detailed markdown reports (`climate_risk_report.md`) for each analysis. These reports are automatically saved to your local machine:

1. **Reports are saved in the outputs/results directory**:
   ```
   outputs/
   └── results/
       └── climate_risk_report.md
   ```

2. **Each report includes**:
   - Executive Summary with key findings
   - Data Analysis section with metrics
   - Visual Evidence section describing charts
   - Risk Assessment and Implications
   - Actionable Recommendations
   - References to data sources and chart paths

3. **Reports are automatically accessible** on your host machine through the volume mount:
   ```bash
   # After running queries, check the outputs directory
   ls outputs/results/
   cat outputs/results/climate_risk_report.md
   ```

## 🐳 Docker Compose (Simplified)

For easier volume management, use Docker Compose:

```bash
# Navigate to docker directory
cd deployment/docker

# Interactive chatbot (recommended)
docker-compose run --rm climate-risk

# Single query with custom question
docker-compose run --rm climate-risk run_query "How does Brazil's climate risk compare?"

# Batch processing all questions
docker-compose run --rm climate-risk-batch

# Or use the predefined services directly
docker-compose up climate-risk          # Interactive chatbot
docker-compose up climate-risk-query    # Single query
docker-compose up climate-risk-batch    # Batch processing
```

**Benefits of Docker Compose:**
- ✅ Automatic volume mounting for consolidated `outputs/` directory
- ✅ Simplified commands
- ✅ Environment file management
- ✅ Consistent configuration

## 🛠️ Troubleshooting Docker Build Issues

If you encounter `EOF` errors during Docker build:

### **Common Solutions:**

1. **Restart Docker Desktop**:
   ```bash
   # Close Docker Desktop completely and restart it
   # Wait for Docker to fully start before trying again
   ```

2. **Try the simple build**:
   ```bash
   make docker-build-simple
   ```

3. **Check Docker resources**:
   - Increase Docker Desktop memory allocation (Settings > Resources > Memory)
   - Ensure sufficient disk space (at least 2GB free)

4. **Manual build with verbose output**:
   ```bash
   docker build -t climate-risk -f deployment/docker/Dockerfile . --no-cache --progress=plain
   ```

5. **Alternative: Use Docker Compose**:
   ```bash
   cd deployment/docker
   docker-compose build
   ```

### **If build still fails:**
- Check Docker Desktop is running properly
- Try building with `--no-cache` flag
- Restart your computer if Docker seems unresponsive

## 🐳 Docker Commands Summary

- **`chatbot`** - Interactive conversational interface ⭐ **PRIMARY**
- **`run_query "question"`** - Single query execution
- **`run_all`** - Full submission generation
- **`run`** - Default query execution
