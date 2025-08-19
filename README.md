# Climate Risk Chatbot

A conversational AI chatbot powered by CrewAI for agricultural climate risk analysis. It processes data from internal APIs to answer complex questions about global commodity crop risk, providing insights on climate volatility and production forecasts.

## 📋 Technical Challenge - Q&A Results

**Submission Date:** 2025-08-19 01:34:05  
**Total Questions Processed:** 10  
**Success Rate:** 100.0%  
**Execution Time:** 152.94 seconds

### Question 1: 🌡️ Current Climate Risk
**Question:** What country has the highest current climate risk?

**Answer:**
The country with the highest current climate risk in 2025 is **Pakistan**, specifically for the commodity **Rice**, with a **WAPR (Weather-Adjusted Production Risk) value of 48.8**. This indicates that among all tracked countries and major crops, Pakistan's rice sector faces the most acute climate-related production volatility at this time.

**Summary Table**

| Country   | Country Code | Commodity | 2025 avg WAPR (Risk Score) |
|-----------|--------------|-----------|----------------------------|
| Pakistan  | PK           | Rice      | 48.8                       |

---

### Question 2: 🇧🇷 Brazil Risk Comparison
**Question:** How does Brazil's 2025 climate risk compare to its 10-year average?

**Answer:**
Brazil's **2025 climate risk** for major commodity crops shows a mixed pattern versus its 10-year average: **soybeans and sugar cane face notably higher risk** in 2025, while coffee and cocoa experience less or similar risk, and corn and rice risks remain steady. The most significant increases appear in **soybeans (+6.9 risk points, "More risky")** and **sugar cane (+10.3 risk points, "More risky")**, while coffee is "less risky" (-5.2 points) and cocoa also sees reduced risk.

**Summary Table**

| Commodity              | 10-Year Avg Risk | 2025 Risk | 2025 vs. Avg (Δ) | Risk Comparison   |
|------------------------|------------------|-----------|------------------|------------------|
| Cocoa beans            | 26.0             | 14.2      | -11.8            | Just as risky    |
| Coffee, green          | 40.9             | 35.7      | -5.2             | Less risky       |
| Corn: Commodity Tracked| 20.9             | 31.1      | +10.2            | Just as risky    |
| Rice                   | 25.0             | 28.2      | +3.2             | Just as risky    |
| Soya beans             | 26.1             | 36.5      | +6.9             | More risky       |
| Sugar cane             | 27.6             | 37.9      | +10.3            | More risky       |

---

### Question 3: 📅 Historical Similarity
**Question:** What year was most similar to this season in terms of climate risk?

**Answer:**
For the current 2025 growing season, the **most similar historical years in terms of climate risk** for major global commodity crops are primarily **2021 and 2022**, exhibiting low to moderate risk levels based on WAPR scores. For example, the global seasons for **oil palm fruit, soya beans, and rice** most resemble **2021**, and **wheat** is most similar to **2022**. This pattern is consistent across numerous key producing nations and commodities, indicating that the **2021 and 2022 seasons provide the best recent analogues for supply chain risk management and yield expectations in 2025**.

**Summary Table**

| Commodity           | Country/Region    | Most Similar Year | Historical WAPR | Risk Category    | Star Rating | Production    | Area Harvested | Yield | Yield Rating |
|---------------------|------------------|------------------|-----------------|------------------|-------------|---------------|----------------|-------|--------------|
| Oil palm fruit      | Global           | 2021             | 17.5            | Low              | 4           | 73,075,000    | 25,362,000     | 2.88  | Good         |
| Soya beans          | Global           | 2021             | 27.9            | Low              | 3           | 360,541,000   | 131,574,000    | 2.74  | Neutral      |
| Cocoa beans         | Global           | 2018             | 29.6            | Low              | 3           | 5,506,006     | 11,414,102     | 0.48  | Neutral      |
| Wheat               | Global           | 2022             | 17.1            | Low              | 4           | 789,014,000   | 219,580,000    | 3.59  | Good         |
| Corn                | Global           | 2021             | 23.2            | Low              | 4           | 1,217,673,000 | 206,834,000    | 5.89  | Good         |
| Rice                | Global           | 2021             | 32.7            | Moderate         | 3           | 513,820,000   | 165,614,000    | 3.10  | Neutral      |

---

### Question 4: 🌍 Global Forecast
**Question:** What is the global average climate risk forecast for 2025?

**Answer:**
The **global average climate risk forecast for 2025**—measured as the average WAPR (Weather Adjusted Production Risk) across key commodity crops—ranges from **16.5 to 27.4** depending on the crop, with the highest average risk predicted for **soya beans (27.4)** and the lowest for **oil palm fruit (16.5)**. These values signal a moderate to elevated global climate risk outlook for major agricultural commodities in 2025.

**Summary Table**

| Commodity             | Global Avg WAPR (2025) | Global Max WAPR (2025) |
|-----------------------|-----------------------|------------------------|
| Cocoa beans           | 26.4                  | 56.1                   |
| Coffee, green         | 25.6                  | 48.0                   |
| Corn: Commodity Tracked| 22.8                 | 40.8                   |
| Oil palm fruit        | 16.5                  | 33.8                   |
| Rice                  | 25.5                  | 46.2                   |
| Soya beans            | 27.4                  | 51.2                   |

---

### Question 5: 🇪🇺 EU Risk Comparison
**Question:** How does EU's climate risk in 2025 compare to 2024?

**Answer:**
**EU climate risk is projected to improve in 2025 compared to 2024.** Across major crop risk metrics, the average risk score for the European Union decreases in 2025 for all displayed commodities, with risk levels shifting from "More risky" or "Just as risky" in 2024 to either "Less risky" or lower scores in 2025.

**Summary Table**

| Commodity | 2024 Risk Score | 2025 Risk Score | Historical Risk Score | 2025 vs 2024 | 2024 Risk Level    |
|-----------|----------------|----------------|----------------------|--------------|--------------------|
| Corn      | 30.5           | 16.6           | 21.6                 | Lower        | More risky         |
| Wheat     | 26.6           | 23.5           | 30.3                 | Lower        | Less risky         |
| Rice      | 41.4           | 35.0           | 38.6                 | Lower        | Just as risky      |

---

### Question 6: 📊 Lowest Risk Countries
**Question:** What are the top 3 countries with the lowest historical climate risk?

**Answer:**
The three countries with the **lowest historical climate risk** (as measured by average historical WAPR across all major commodities) are **Cambodia**, **Malaysia**, and **Cameroon**. Cambodia leads with the lowest average risk score of **13.0**, followed by Malaysia at **17.9**, and Cameroon at **19.2**.

**Summary Table**

| Country   | Average Historical Climate Risk (WAPR) |
|-----------|----------------------------------------|
| Cambodia  | 13.0                                   |
| Malaysia  | 17.9                                   |
| Cameroon  | 19.2                                   |

---

### Question 7: 📈 Risk Trend Analysis
**Question:** What is the trend in maximum climate risk from 2016 to 2025?

**Answer:**
The maximum global climate risk score (WAPR) for commodity crops **peaked in 2017 and 2023 at 100.0**, before dropping sharply to **89.6 in 2024** and then declining further to **56.1 in 2025**. This indicates that while risk levels were extremely elevated through much of the period, there has been a notable decline in projected maximum risk by 2025.

**Summary Table**

| Year | Maximum Climate Risk (WAPR) |
|------|----------------------------|
| 2016 | 88.8                       |
| 2017 | 100.0                      |
| 2018 | 90.1                       |
| 2019 | 85.7                       |
| 2020 | 86.6                       |
| 2021 | 86.8                       |
| 2022 | 89.0                       |
| 2023 | 100.0                      |
| 2024 | 89.6                       |
| 2025 | 56.1                       |

---

### Question 8: 🇮🇳 India Risk Change
**Question:** How has India's climate risk changed from 2024 to 2025?

**Answer:**
In the past year, **India's overall climate risk for major commodity crops has remained mixed but largely stable**, with risk increasing for some crops (notably Wheat, Coffee, and Soya beans) and decreasing or stable for others (Corn, Rice, Sugar cane, Cocoa). The average risk score across key commodities shifted only modestly between **2024 and 2025**, suggesting neither a dramatic escalation nor marked improvement in climate pressure on India's agricultural sector.

**Summary Table**

| Commodity           | Historical Risk Score | 2024 Risk Score | 2025 Risk Score | 2025 Risk Level         |
|---------------------|----------------------|-----------------|-----------------|-------------------------|
| Sugar cane          | 34.0                 | 30.6            | 30.0            | Just as risky           |
| Soya beans          | 36.7                 | 42.1            | 36.4            | Much more risky         |
| Corn                | 38.1                 | 29.2            | 24.3            | Less risky              |
| Wheat               | 41.8                 | 34.4            | 43.3            | More risky              |
| Cocoa beans         | 47.0                 | 44.9            | 45.7            | Just as risky           |
| Rice                | 43.5                 | 35.5            | 41.3            | Less risky              |
| Coffee, green       | 37.9                 | 46.3            | 45.0            | Much more risky         |

---

### Question 9: 🌾 Yield vs Risk
**Question:** What is the relationship between yield rating and risk category?

**Answer:**
For the current 2025 growing season, the analysis shows that a **higher yield rating** is significantly more likely to occur in a **Low or Moderate risk category**. In contrast, "High" and "Very High" risk categories are much less likely to be associated with favorable yield ratings such as "Good" or "Great." The most frequent pairing is **Neutral or Good yield ratings** with **Low or Moderate risk**.

**Summary Table**

| Yield Rating | Risk Category     | Count |
|--------------|------------------|-------|
| Fair         | Low              | 2     |
| Fair         | Moderate         | 1     |
| Good         | Low              | 12    |
| Good         | Moderate         | 7     |
| Good         | High             | 1     |
| Good         | Moderately High  | 1     |
| Good         | Very High        | 1     |
| Great        | High             | 1     |
| Neutral      | Low              | 22    |
| Neutral      | Moderate         | 15    |
| Neutral      | High             | 4     |
| Neutral      | Moderately High  | 2     |

---

### Question 10: ⚠️ Risk Spikes
**Question:** Which regions are showing spikes in upcoming seasonal climate risk?

**Answer:**
Regions showing notable spikes in upcoming seasonal climate risk include **India (Wheat)**, **Pakistan (Wheat)**, and **Bangladesh (Rice)**, each flagged as "More risky" and recording some of the highest projected risk scores for the coming season. Several South American producers (notably Brazil and Argentina) also appear with elevated risk, particularly for soybeans and corn.

**Summary Table**

| Country      | Commodity                 | Upcoming Year Risk Score | Risk Level     |
|--------------|---------------------------|--------------------------|---------------|
| **India**        | Wheat                     | **43.3**                  | More risky     |
| **Pakistan**     | Wheat                     | **42.1**                  | More risky     |
| **Bangladesh**   | Rice                      | **41.2**                  | More risky     |
| Brazil       | Soya beans                | 33.0                     | More risky     |
| Argentina    | Corn: Commodity Tracked   | 31.4                     | More risky     |
| Argentina    | Soya beans                | 30.3                     | More risky     |
| China        | Wheat                     | 28.9                     | Less risky     |
| Brazil       | Rice                      | 28.5                     | Just as risky  |
| Indonesia    | Rice                      | 21.9                     | Just as risky  |
| Brazil       | Corn: Commodity Tracked   | 18.8                     | Just as risky  |

---

## 📊 Data Sources Used
- climate_risk_by_country - Basic climate risk metrics by country
- climate_risk_compared_to_historical - Risk level comparisons to 10-year averages
- climate_risk_current_vs_historical - Detailed trend analysis with daily data
- climate_risk_global_avg_max - Global averages and maximums by year
- climate_risk_most_similar_year - Historical year similarity analysis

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

## 📋 Technical Challenge - Q&A Results

**Submission Date:** 2025-08-19 01:34:05  
**Total Questions Processed:** 10  
**Success Rate:** 100.0%  
**Execution Time:** 152.94 seconds

### Question 1: 🌡️ Current Climate Risk
**Question:** What country has the highest current climate risk?

**Answer:**
The country with the highest current climate risk in 2025 is **Pakistan**, specifically for the commodity **Rice**, with a **WAPR (Weather-Adjusted Production Risk) value of 48.8**. This indicates that among all tracked countries and major crops, Pakistan's rice sector faces the most acute climate-related production volatility at this time.

**Summary Table**

| Country   | Country Code | Commodity | 2025 avg WAPR (Risk Score) |
|-----------|--------------|-----------|----------------------------|
| Pakistan  | PK           | Rice      | 48.8                       |

---

### Question 2: 🇧🇷 Brazil Risk Comparison
**Question:** How does Brazil's 2025 climate risk compare to its 10-year average?

**Answer:**
Brazil's **2025 climate risk** for major commodity crops shows a mixed pattern versus its 10-year average: **soybeans and sugar cane face notably higher risk** in 2025, while coffee and cocoa experience less or similar risk, and corn and rice risks remain steady. The most significant increases appear in **soybeans (+6.9 risk points, "More risky")** and **sugar cane (+10.3 risk points, "More risky")**, while coffee is "less risky" (-5.2 points) and cocoa also sees reduced risk.

**Summary Table**

| Commodity              | 10-Year Avg Risk | 2025 Risk | 2025 vs. Avg (Δ) | Risk Comparison   |
|------------------------|------------------|-----------|------------------|------------------|
| Cocoa beans            | 26.0             | 14.2      | -11.8            | Just as risky    |
| Coffee, green          | 40.9             | 35.7      | -5.2             | Less risky       |
| Corn: Commodity Tracked| 20.9             | 31.1      | +10.2            | Just as risky    |
| Rice                   | 25.0             | 28.2      | +3.2             | Just as risky    |
| Soya beans             | 26.1             | 36.5      | +6.9             | More risky       |
| Sugar cane             | 27.6             | 37.9      | +10.3            | More risky       |

---

### Question 3: 📅 Historical Similarity
**Question:** What year was most similar to this season in terms of climate risk?

**Answer:**
For the current 2025 growing season, the **most similar historical years in terms of climate risk** for major global commodity crops are primarily **2021 and 2022**, exhibiting low to moderate risk levels based on WAPR scores. For example, the global seasons for **oil palm fruit, soya beans, and rice** most resemble **2021**, and **wheat** is most similar to **2022**. This pattern is consistent across numerous key producing nations and commodities, indicating that the **2021 and 2022 seasons provide the best recent analogues for supply chain risk management and yield expectations in 2025**.

**Summary Table**

| Commodity           | Country/Region    | Most Similar Year | Historical WAPR | Risk Category    | Star Rating | Production    | Area Harvested | Yield | Yield Rating |
|---------------------|------------------|------------------|-----------------|------------------|-------------|---------------|----------------|-------|--------------|
| Oil palm fruit      | Global           | 2021             | 17.5            | Low              | 4           | 73,075,000    | 25,362,000     | 2.88  | Good         |
| Soya beans          | Global           | 2021             | 27.9            | Low              | 3           | 360,541,000   | 131,574,000    | 2.74  | Neutral      |
| Cocoa beans         | Global           | 2018             | 29.6            | Low              | 3           | 5,506,006     | 11,414,102     | 0.48  | Neutral      |
| Wheat               | Global           | 2022             | 17.1            | Low              | 4           | 789,014,000   | 219,580,000    | 3.59  | Good         |
| Corn                | Global           | 2021             | 23.2            | Low              | 4           | 1,217,673,000 | 206,834,000    | 5.89  | Good         |
| Rice                | Global           | 2021             | 32.7            | Moderate         | 3           | 513,820,000   | 165,614,000    | 3.10  | Neutral      |

---

### Question 4: 🌍 Global Forecast
**Question:** What is the global average climate risk forecast for 2025?

**Answer:**
The **global average climate risk forecast for 2025**—measured as the average WAPR (Weather Adjusted Production Risk) across key commodity crops—ranges from **16.5 to 27.4** depending on the crop, with the highest average risk predicted for **soya beans (27.4)** and the lowest for **oil palm fruit (16.5)**. These values signal a moderate to elevated global climate risk outlook for major agricultural commodities in 2025.

**Summary Table**

| Commodity             | Global Avg WAPR (2025) | Global Max WAPR (2025) |
|-----------------------|-----------------------|------------------------|
| Cocoa beans           | 26.4                  | 56.1                   |
| Coffee, green         | 25.6                  | 48.0                   |
| Corn: Commodity Tracked| 22.8                 | 40.8                   |
| Oil palm fruit        | 16.5                  | 33.8                   |
| Rice                  | 25.5                  | 46.2                   |
| Soya beans            | 27.4                  | 51.2                   |

---

### Question 5: 🇪🇺 EU Risk Comparison
**Question:** How does EU's climate risk in 2025 compare to 2024?

**Answer:**
**EU climate risk is projected to improve in 2025 compared to 2024.** Across major crop risk metrics, the average risk score for the European Union decreases in 2025 for all displayed commodities, with risk levels shifting from "More risky" or "Just as risky" in 2024 to either "Less risky" or lower scores in 2025.

**Summary Table**

| Commodity | 2024 Risk Score | 2025 Risk Score | Historical Risk Score | 2025 vs 2024 | 2024 Risk Level    |
|-----------|----------------|----------------|----------------------|--------------|--------------------|
| Corn      | 30.5           | 16.6           | 21.6                 | Lower        | More risky         |
| Wheat     | 26.6           | 23.5           | 30.3                 | Lower        | Less risky         |
| Rice      | 41.4           | 35.0           | 38.6                 | Lower        | Just as risky      |

---

### Question 6: 📊 Lowest Risk Countries
**Question:** What are the top 3 countries with the lowest historical climate risk?

**Answer:**
The three countries with the **lowest historical climate risk** (as measured by average historical WAPR across all major commodities) are **Cambodia**, **Malaysia**, and **Cameroon**. Cambodia leads with the lowest average risk score of **13.0**, followed by Malaysia at **17.9**, and Cameroon at **19.2**.

**Summary Table**

| Country   | Average Historical Climate Risk (WAPR) |
|-----------|----------------------------------------|
| Cambodia  | 13.0                                   |
| Malaysia  | 17.9                                   |
| Cameroon  | 19.2                                   |

---

### Question 7: 📈 Risk Trend Analysis
**Question:** What is the trend in maximum climate risk from 2016 to 2025?

**Answer:**
The maximum global climate risk score (WAPR) for commodity crops **peaked in 2017 and 2023 at 100.0**, before dropping sharply to **89.6 in 2024** and then declining further to **56.1 in 2025**. This indicates that while risk levels were extremely elevated through much of the period, there has been a notable decline in projected maximum risk by 2025.

**Summary Table**

| Year | Maximum Climate Risk (WAPR) |
|------|----------------------------|
| 2016 | 88.8                       |
| 2017 | 100.0                      |
| 2018 | 90.1                       |
| 2019 | 85.7                       |
| 2020 | 86.6                       |
| 2021 | 86.8                       |
| 2022 | 89.0                       |
| 2023 | 100.0                      |
| 2024 | 89.6                       |
| 2025 | 56.1                       |

---

### Question 8: 🇮🇳 India Risk Change
**Question:** How has India's climate risk changed from 2024 to 2025?

**Answer:**
In the past year, **India's overall climate risk for major commodity crops has remained mixed but largely stable**, with risk increasing for some crops (notably Wheat, Coffee, and Soya beans) and decreasing or stable for others (Corn, Rice, Sugar cane, Cocoa). The average risk score across key commodities shifted only modestly between **2024 and 2025**, suggesting neither a dramatic escalation nor marked improvement in climate pressure on India's agricultural sector.

**Summary Table**

| Commodity           | Historical Risk Score | 2024 Risk Score | 2025 Risk Score | 2025 Risk Level         |
|---------------------|----------------------|-----------------|-----------------|-------------------------|
| Sugar cane          | 34.0                 | 30.6            | 30.0            | Just as risky           |
| Soya beans          | 36.7                 | 42.1            | 36.4            | Much more risky         |
| Corn                | 38.1                 | 29.2            | 24.3            | Less risky              |
| Wheat               | 41.8                 | 34.4            | 43.3            | More risky              |
| Cocoa beans         | 47.0                 | 44.9            | 45.7            | Just as risky           |
| Rice                | 43.5                 | 35.5            | 41.3            | Less risky              |
| Coffee, green       | 37.9                 | 46.3            | 45.0            | Much more risky         |

---

### Question 9: 🌾 Yield vs Risk
**Question:** What is the relationship between yield rating and risk category?

**Answer:**
For the current 2025 growing season, the analysis shows that a **higher yield rating** is significantly more likely to occur in a **Low or Moderate risk category**. In contrast, "High" and "Very High" risk categories are much less likely to be associated with favorable yield ratings such as "Good" or "Great." The most frequent pairing is **Neutral or Good yield ratings** with **Low or Moderate risk**.

**Summary Table**

| Yield Rating | Risk Category     | Count |
|--------------|------------------|-------|
| Fair         | Low              | 2     |
| Fair         | Moderate         | 1     |
| Good         | Low              | 12    |
| Good         | Moderate         | 7     |
| Good         | High             | 1     |
| Good         | Moderately High  | 1     |
| Good         | Very High        | 1     |
| Great        | High             | 1     |
| Neutral      | Low              | 22    |
| Neutral      | Moderate         | 15    |
| Neutral      | High             | 4     |
| Neutral      | Moderately High  | 2     |

---

### Question 10: ⚠️ Risk Spikes
**Question:** Which regions are showing spikes in upcoming seasonal climate risk?

**Answer:**
Regions showing notable spikes in upcoming seasonal climate risk include **India (Wheat)**, **Pakistan (Wheat)**, and **Bangladesh (Rice)**, each flagged as "More risky" and recording some of the highest projected risk scores for the coming season. Several South American producers (notably Brazil and Argentina) also appear with elevated risk, particularly for soybeans and corn.

**Summary Table**

| Country      | Commodity                 | Upcoming Year Risk Score | Risk Level     |
|--------------|---------------------------|--------------------------|---------------|
| **India**        | Wheat                     | **43.3**                  | More risky     |
| **Pakistan**     | Wheat                     | **42.1**                  | More risky     |
| **Bangladesh**   | Rice                      | **41.2**                  | More risky     |
| Brazil       | Soya beans                | 33.0                     | More risky     |
| Argentina    | Corn: Commodity Tracked   | 31.4                     | More risky     |
| Argentina    | Soya beans                | 30.3                     | More risky     |
| China        | Wheat                     | 28.9                     | Less risky     |
| Brazil       | Rice                      | 28.5                     | Just as risky  |
| Indonesia    | Rice                      | 21.9                     | Just as risky  |
| Brazil       | Corn: Commodity Tracked   | 18.8                     | Just as risky  |

---

## 📊 Data Sources Used
- climate_risk_by_country - Basic climate risk metrics by country
- climate_risk_compared_to_historical - Risk level comparisons to 10-year averages
- climate_risk_current_vs_historical - Detailed trend analysis with daily data
- climate_risk_global_avg_max - Global averages and maximums by year
- climate_risk_most_similar_year - Historical year similarity analysis