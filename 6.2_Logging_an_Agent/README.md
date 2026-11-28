# 6.2 Logging an Agent

This section teaches you how to instrument an LLM agent with Splunk AO logging for full observability. By the end, you'll understand manual logging, automated SDK integration, span types, decorators, and the OpenAI Agents SDK integration.

## Prerequisites

- Python 3.11+
- OpenAI API key
- Splunk AO API key and project

## Setup

```bash
cd 6.2_Logging_an_Agent
pip install -r requirements.txt
```

Create a `.env` file with your credentials:
```
OPENAI_API_KEY=your_openai_key
SPLUNK_AO_API_KEY=your_splunk_ao_api_key
SPLUNK_AO_CONSOLE_URL=https://your-console-url
# Splunk Observability Cloud instead? Replace the two lines above with
# SPLUNK_AO_REALM and SPLUNK_AO_O11Y_TOKEN (see the root .env.example)
SPLUNK_AO_PROJECT=your_project_name
SPLUNK_AO_AGENT_STREAM=your_agent_stream_name
```

## Lessons Overview

### Lesson 1: Manual Logging Basics (`01_manual_logging_basics.ipynb`)
**SplunkAOLogger fundamentals: session → trace → spans → conclude → flush**

Learn the core building blocks of Splunk AO logging:
- Initialize the SplunkAOLogger with project and agent_stream
- Understand the hierarchy: Sessions → Traces → Spans
- Start sessions and traces for organizing logs
- Add LLM spans with full metadata (tokens, latency, temperature)
- Conclude traces with final output and status codes
- Flush logs to send them to Splunk AO
- Build multi-turn conversations with proper logging structure

### Lesson 2: Span Types & Metadata (`02_span_types_and_metadata.ipynb`)
**Deep dive into the 4 span types and rich metadata capture**

Learn the different span types Splunk AO supports:
- **LLM Spans**: Model calls with tokens, latency, temperature, finish_reason
- **Tool Spans**: Function/API executions with tool name, arguments, and results
- **Retriever Spans**: RAG operations with queries, documents, relevance scores, and sources
- **Workflow Spans**: Multi-step processes with step counts and durations
- Best practices for JSON structured inputs/outputs
- Using tags for filterable metadata

### Lesson 3: The @log Decorator (`03_log_decorator.ipynb`)
**Quick function instrumentation with decorators**

Use decorators for rapid observability:
- Basic `@log` decorator - one line to instrument any function
- Automatic capture of function arguments as input
- Automatic capture of return values as output
- Automatic duration measurement
- Customizing span names and span types
- Decorating multiple functions in a pipeline
- Decorating LLM wrapper functions (summarize, classify, answer)
- Building a smart assistant with automatic logging

### Lesson 4: Splunk AO OpenAI SDK (`04_galileo_openai_sdk.ipynb`)
**Zero-config automatic logging with the Splunk AO OpenAI wrapper**

Get logging for free with minimal code changes:
- Import change: `from splunk_ao.openai import openai` instead of standard OpenAI
- Automatic capture of tokens, latency, and model information
- Tool/function calls logged automatically
- Grouping calls into traces with `start_trace()`
- **OpenAI Agents SDK Integration**:
  - Using `SplunkAOTracingProcessor` with `set_trace_processors()`
  - Logging agents with tools (Bitcoin price, weather, math)
  - File search and web search tool logging
  - Custom function tools with RAG simulation
  - Agent handoffs between specialized agents (Triage → Complaints/Inquiry)
- Comparison table: Manual vs Automatic logging

## File Structure

```
6.2_Logging_an_Agent/
├── README.md                           # This file
├── agent_utils.py                      # Shared utilities and sample data
├── 01_manual_logging_basics.ipynb      # Manual SplunkAOLogger usage
├── 02_span_types_and_metadata.ipynb    # Span types & rich metadata
├── 03_log_decorator.ipynb              # @log decorator usage
└── 04_galileo_openai_sdk.ipynb         # Automatic logging with SDK & Agents
```

## Key Concepts

### The Logging Hierarchy
```
Session (e.g., user conversation)
└── Trace (e.g., single question/answer)
    ├── Span (e.g., LLM call)
    ├── Span (e.g., tool call)
    └── Span (e.g., retriever call)
```

### Span Types Summary

| Span Type | Use For | Key Metadata |
|-----------|---------|--------------|
| **LLM Span** | Language model calls | model, tokens, temperature |
| **Tool Span** | Tool/function executions | tool name, args, result |
| **Workflow Span** | Multi-step processes | steps, duration |
| **Retriever Span** | RAG/document retrieval | documents, scores |

### @log Decorator Benefits

| Feature | Benefit |
|---------|---------|
| Automatic input capture | Function args become span input |
| Automatic output capture | Return value becomes span output |
| Automatic timing | Duration measured precisely |
| Error capture | Exceptions logged with stack trace |
| Minimal code changes | Just add `@log` to existing functions |

## Tips for Course Followers

1. **Run notebooks in order** - Each builds on concepts from the previous
2. **Check the Splunk AO dashboard** after each notebook to see your logs
3. **Pay attention to the metadata** - Understanding what to log is key for debugging
4. **Try the OpenAI Agents examples** - See how complex agent workflows are logged

## What You'll Be Able to Do After This Section

✅ Manually log sessions, traces, and spans with full control  
✅ Use automatic logging for rapid development  
✅ Model your agent as different span types for debuggability  
✅ Capture rich metadata (tokens, latency, tool calls, etc.)  
✅ Use @log decorators for quick instrumentation  
✅ Log OpenAI Agents SDK applications with Splunk AO tracing  
✅ Choose the right logging approach for each situation  

## Next Section

In **Section 6.3: Applications of Logging**, you'll learn practical scripts to generate logs for practicing dashboard navigation and analysis.
