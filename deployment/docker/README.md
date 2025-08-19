# Climate Risk Crew - Docker Setup

Interactive CrewAI climate risk chatbot using Docker.

## 🚀 Quick Start

```bash
# Build the Docker image
docker build -t climate-risk -f deployment/docker/Dockerfile .

# Interactive chatbot (PRIMARY - recommended)
docker run --rm -it --env-file deployment/docker/.env.docker climate-risk chatbot

# Single query
docker run --rm --env-file deployment/docker/.env.docker climate-risk run_query "What country has the highest climate risk?"

# Generate full submission
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/results:/app/results climate-risk run_all
```

## 🤖 Interactive Chatbot Mode

The main feature - have a conversation with the Climate Risk Crew:

```bash
docker build -t climate-risk -f deployment/docker/Dockerfile .
docker run --rm -it --env-file deployment/docker/.env.docker climate-risk chatbot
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
docker run --rm -it --env-file deployment/docker/.env.docker climate-risk chatbot

# Single query
docker run --rm --env-file deployment/docker/.env.docker climate-risk run_query "Your question here"

# Generate complete submission
docker run --rm --env-file deployment/docker/.env.docker -v $(pwd)/results:/app/results climate-risk run_all

# Show available commands
docker run --rm climate-risk
```

## 📊 Results

- **Interactive chatbot**: Responses shown in real-time conversation
- **Single queries**: Results displayed in terminal  
- **Batch processing**: Creates comprehensive submission in `./results/` directory

## 🐳 Docker Commands Summary

- **`chatbot`** - Interactive conversational interface ⭐ **PRIMARY**
- **`run_query "question"`** - Single query execution
- **`run_all`** - Full submission generation
- **`run`** - Default query execution
