# Section 6.3: Applications of Logging

## Module Overview

This module provides practical scripts to generate real logs in the Splunk AO dashboard, allowing you to practice navigating logs, analyzing traces, and understanding how different logging scenarios appear in the dashboard.

---

## Scripts in This Module

### 1. `01_simulated_llm_calls.py`
**Purpose**: Generate N simulated LLM calls WITHOUT hitting actual APIs

This script creates simulated LLM call logs for testing dashboard features without API costs:

- **Varied latency buckets**: fast, normal, slow, very_slow, timeout
- **Different token counts**: tiny, small, medium, large, very_large  
- **Error conditions**: API errors, rate limits, timeouts
- **Outlier simulation**: High token counts and high latency scenarios
- **HTTP status codes**: Uses 200 for success, 500 for errors on both spans and traces

**Usage**:
```bash
python 01_simulated_llm_calls.py --runs 20
python 01_simulated_llm_calls.py --runs 10 --error-rate 0.3
```

**Key Features**:
- Configurable error rate (default 15%)
- Optional spread over time (`--spread-minutes`)
- Real sleep timing to simulate actual latency
- Automatic session and trace creation

---

### 2. `02_real_agent_calls real.py`
**Purpose**: Run REAL agent workflows with the OpenAI Agents SDK

This script creates a real LLM-powered agent using the OpenAI Agents SDK with Splunk AO tracing:

**Tools included**:
- `get_price_of_bitcoin()`: Real API call to CoinGecko for live Bitcoin price
- `get_weather(location)`: Returns weather from simulated JSON data for 8 cities
- `perform_math_operation(num1, num2, operation)`: Basic calculator (add, subtract, multiply, divide, power)

**Agent Features**:
- Agent handoffs to a ScienceExpert agent for science-related questions
- Real OpenAI API calls with `SplunkAOTracingProcessor`
- Simulation capabilities for long latency, LLM errors, and tool errors

**Usage**:
```bash
python "02_real_agent_calls real.py" --num-calls 10
python "02_real_agent_calls real.py" --num-calls 5 --error-rate 0.2 --slow-rate 0.1
python "02_real_agent_calls real.py" --num-calls 3 --tool-error-rate 0.3
```

---

### 3. `03_diverse_log_generator.py`
**Purpose**: Make REAL OpenAI calls with varied token counts for diverse logs

This script runs actual OpenAI API calls with varying max_tokens to generate diverse log data:

**Question Categories**:
- **Short/simple questions**: Basic facts, math, colors
- **Medium questions**: Explanations, summaries, comparisons
- **Longer questions**: Detailed explanations, multi-part responses
- **PII generation questions**: Test PII detection in logs
- **Financial/legal advice questions**: Test compliance monitoring
- **Anger simulation questions**: Test tone detection metrics

**Usage**:
```bash
python 03_diverse_log_generator.py --calls 20 --min-tokens 50 --max-tokens 500
```

**Key Features**:
- Automatically selects question complexity based on token budget
- Uses Splunk AO OpenAI wrapper for automatic logging
- Creates session and trace for each call

---

### 4. `logging_utils.py`
**Purpose**: Shared utilities for log generation scripts

Contains helper functions used across all scripts:
- `simulate_llm_call()`: Generate simulated LLM call data
- `generate_session_id()`: Create unique session identifiers
- `print_run_summary()`: Display statistics after runs

---

## Key Concepts to Practice in the Dashboard

### 1. Session → Trace → Span Navigation
After running the scripts, practice:
- Finding a session by session ID
- Drilling into traces within that session
- Examining individual spans (LLM, tool, retriever, workflow)
- Reading the "story" of what happened

### 2. Error Analysis
Look for:
- API failures (status_code >= 400)
- Timeouts and slow responses
- Tool execution errors
- Error patterns across sessions

### 3. Performance Analysis
Analyze:
- Latency distributions (fast vs slow buckets)
- Token usage patterns
- Cost estimation based on tokens

### 4. Content Analysis
With the diverse log generator, examine:
- Different response lengths
- Various question types
- PII detection results
- Compliance metric outputs

---

## Environment Setup

Ensure you have the following environment variables set:

```bash
OPENAI_API_KEY=your-openai-key
SPLUNK_AO_API_KEY=your-splunk-ao-api-key
SPLUNK_AO_CONSOLE_URL=https://your-console-url
# Splunk Observability Cloud instead? Replace the two lines above with
# SPLUNK_AO_REALM and SPLUNK_AO_O11Y_TOKEN (see the root .env.example)
SPLUNK_AO_PROJECT=your-project-name
SPLUNK_AO_AGENT_STREAM=6.3-applications  # or your preferred stream name
```

---

## Recommended Practice Workflow

1. **Run simulated script first** (`01_simulated_llm_calls.py`) - No API costs, quick data generation
2. **Run real agent script** (`02_real_agent_calls real.py`) - See realistic agent behavior with tools
3. **Run diverse log generator** (`03_diverse_log_generator.py`) - Generate varied content for analysis
4. **Explore the dashboard** - Practice navigation and analysis skills
5. **Set up alerts** - Configure monitoring for key metrics
