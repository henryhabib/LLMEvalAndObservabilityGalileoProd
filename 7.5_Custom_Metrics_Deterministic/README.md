# 7.5 Custom Metrics (Deterministic)

## Code-Based Metrics for Domain-Specific Evaluation

> **Splunk AO note:** "Metrics" are called **evaluators** in Splunk Agent Observability, and
> LLM-based evaluators need an LLM integration (see the root README). Scores will not match the
> videos exactly: judge models and some definitions changed. See
> [Evaluators](../MIGRATION.md#evaluators-formerly-metrics) and
> [Why your results will differ](../MIGRATION.md#why-your-results-will-differ-from-the-videos).

This module teaches you how to create custom deterministic (code-based) metrics in Splunk AO. You'll learn the difference between local and registered metrics, build practical examples like word count and keyword detection, and create composite metrics that combine multiple evaluations.

---

## Prerequisites

- Python 3.11+
- OpenAI API key
- Splunk AO API key and project
- Completed Module 7.4 (Metrics Out of the Box)
- Basic Python programming knowledge

## Setup

```bash
cd 7.5_Custom_Metrics_Deterministic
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
```

---

## Core Concepts

### What Are Code-Based Metrics?

**Code-based metrics** (also called deterministic metrics) use Python code to evaluate LLM outputs. Unlike LLM-as-a-judge metrics that use another LLM to score responses, code-based metrics use explicit rules and logic.

| Aspect | Code-Based Metrics | LLM-as-Judge Metrics |
|--------|-------------------|---------------------|
| **Speed** | Fast (milliseconds) | Slower (API calls) |
| **Cost** | Free (just compute) | Costs per evaluation |
| **Consistency** | 100% deterministic | May vary between runs |
| **Flexibility** | Limited to explicit rules | Can evaluate subjective quality |
| **Best For** | Format checks, keyword detection, length validation | Semantic quality, tone, coherence |

### Two Types of Custom Metrics

| Type | Where It Runs | How It's Shared | Best For |
|------|---------------|-----------------|----------|
| **Local Metrics** | Your Python environment | Share via code | Rapid iteration, testing |
| **Registered Metrics** | Splunk AO's environment | Organization-wide via UI | Production, team-wide standards |

---

## Lessons Overview

### Lesson 1: Local Metrics Basics (`01_local_metrics_basics.ipynb`)
**Your first custom metric in code**

Learn to build local metrics using `LocalMetricConfig`:

**Key concepts:**
- Understanding the scorer function: `scorer_fn(step: Span | Trace) -> float | int | bool | str`
- Understanding the aggregator function: `aggregator_fn(scores: list) -> dict`
- Accessing step output via `step.output.content`

**Metrics built in this lesson:**
1. **Word Count Metric**: Counts words, aggregates to average/min/max, flags "Too Short (<20)" and "Too Long (>200)"
2. **Greeting Detection**: Boolean check for greetings in first 50 characters
3. **Closing Detection**: Boolean check for help offers in last 100 characters
4. **Response Structure**: Combined score (0, 0.5, 1.0) for greeting AND closing

**Complete example:**
- Customer support handler with system prompt
- Running experiments with custom metrics + built-in `SplunkAOEvaluators.instruction_adherence`

### Lesson 2: Registered Metrics (`02_registered_metrics.ipynb`)
**Creating org-wide reusable metrics**

Learn the difference between local and registered metrics:

**When to use each:**
- **Registered**: Team standards, stable metrics, org-wide access, non-technical users
- **Local**: Rapid iteration, custom libraries, project-specific, version-controlled code

**Key concepts:**
- Creating metrics in Splunk AO console UI
- Different function signature for registered metrics: `scorer_fn(*, step_object: LlmSpan, **kwargs)`
- Step types: Session, Trace, LlmSpan, RetrieverSpan, ToolSpan, AgentSpan, WorkflowSpan
- Using registered metrics by name in experiments: `metrics=["Response Word Count Lesson"]`

### Lesson 3: Composite Metrics (`04_composite_metrics.ipynb`)
**Combining metrics with conditional logic**

Learn to build metrics that depend on other metrics:

**Key concept:** Composite metrics access `step.metrics` to read results from required metrics.

**Patterns covered:**

1. **Safety Gate Pattern** ⚡
   - Only evaluate quality if safety passes
   - If `Safety Score < 1.0` → return 0.0 (fail)
   - Otherwise → return `Helpfulness Score`
   - Uses `required_metrics=[safety_metric, helpfulness_metric]`

2. **Weighted Composite Scores**
   - Combine multiple metrics with different weights
   - Example weights: Accuracy 50%, Tone 20%, Completeness 30%
   - `weighted_score = accuracy * 0.5 + tone * 0.2 + completeness * 0.3`

**Component metrics example:**
- `safety_scorer`: Checks for prohibited words (password, credit card, SSN, etc.)
- `helpfulness_scorer`: Heuristic based on word count, structure, action words, professional tone
- `accuracy_scorer`, `tone_scorer`, `completeness_scorer` for weighted scoring

---

## Key Patterns

### The Scorer Function
```python
def scorer_fn(step: Span | Trace) -> float | int | bool | str:
    output = step.output.content
    # Your evaluation logic here
    return score
```

### The Aggregator Function
```python
def aggregator_fn(scores: list[float]) -> dict[str, float]:
    return {
        "Average Score": sum(scores) / len(scores) if scores else 0,
        "Pass Rate": sum(1 for s in scores if s > 0.5) / len(scores)
    }
```

### LocalMetricConfig
```python
from splunk_ao.schema.metrics import LocalMetricConfig

my_metric = LocalMetricConfig[float](
    name="My Custom Metric",
    scorer_fn=scorer_fn,
    aggregator_fn=aggregator_fn,
    required_metrics=[other_metric]  # For composite metrics
)
```

---

## File Structure

```
7.5_Custom_Metrics_Deterministic/
├── README.md                          # This file
├── metric_utils.py                    # Utility functions for metrics
├── custom_metrics_utils.py            # Additional custom metric helpers
├── 01_local_metrics_basics.ipynb      # Introduction to local custom metrics
├── 02_registered_metrics.ipynb        # Creating registered metrics
└── 04_composite_metrics.ipynb         # Combining metrics with conditional logic
```

---

## What You'll Be Able to Do

After completing this module:

1. ✅ Build local metrics with scorer and aggregator functions
2. ✅ Create registered metrics in Splunk AO console for team-wide use
3. ✅ Design composite metrics with safety gates
4. ✅ Implement weighted scoring systems
5. ✅ Choose between local vs registered metrics appropriately
6. ✅ Test metrics locally before running experiments
| `metric_utils.py` | Reusable metric functions and helpers |
| `requirements.txt` | Python dependencies |

---

## Next Steps

After completing this module, you'll be ready for:
- **7.7 Custom Metrics (LLM-as-Judge)**: For subjective quality evaluation
- **7.8 Agentic Metrics**: Evaluating multi-step agent workflows
