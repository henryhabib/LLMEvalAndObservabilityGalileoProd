# 7.4 Metrics Out of the Box

## Selection, Interpretation, and Debugging

> **Splunk AO note:** "Metrics" are called **evaluators** in Splunk Agent Observability, and
> LLM-based evaluators need an LLM integration (see the root README). Scores will not match the
> videos exactly: judge models and some definitions changed. See
> [Evaluators](../MIGRATION.md#evaluators-formerly-metrics) and
> [Why your results will differ](../MIGRATION.md#why-your-results-will-differ-from-the-videos).

This module teaches you how to select, interpret, and debug Splunk AO's out-of-the-box metrics. You'll learn which metrics matter for different application types, how to interpret scores correctly, and how to drill into failures to understand what's going wrong.

---

## Prerequisites

- Python 3.11+
- OpenAI API key
- Splunk AO API key and project
- Completed Module 7.3 (Running Experiments)
- Basic understanding of LLM evaluation concepts

## Setup

```bash
cd 7.4_Metrics_Out_of_the_Box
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

## Core Concept

**Metrics** are quantitative measures that tell you how well your AI is performing. Splunk AO provides out-of-the-box metrics across multiple categories:

| Category | What It Measures | Example Metrics |
|----------|------------------|-----------------|
| **Response Quality** | Accuracy, completeness, adherence | Correctness, Completeness, Ground Truth Adherence |
| **Safety & Compliance** | Risk, harmful content, manipulation | Toxicity, Prompt Injection |
| **Expression** | Style, tone, emotion | Tone (neutral, joy, sadness, anger, etc.) |

---

## Lessons Overview

### Lesson 1: Response Quality Metrics (`02_response_quality_metrics.ipynb`)
**Evaluating completeness and ground truth adherence**

Demonstrates response quality metrics through code experiments:

**Metrics covered:**
- **Completeness**: How much of the retrieved context the response covers. It is a RAG evaluator, so the
  notebook logs a retriever span; without one, Completeness always scores 0
- **Ground Truth Adherence**: How well the response matches expected output

**Experiment Strategy:**
| Experiment | Completeness | Ground Truth Adherence | How |
|------------|--------------|------------------------|-----|
| **GOOD** | HIGH (~1.0) | HIGH (~0.8-1.0) | Correct outputs + full responses (max_tokens=300) |
| **BAD** | LOW (~0.2-0.4) | LOW (~0.1-0.3) | Wrong outputs + truncated responses (max_tokens=15) |

**Key concepts:**
- Creating separate GOOD and BAD datasets
- Using different LLM handlers to control output quality
- Running experiments with `SplunkAOEvaluators.completeness` and `SplunkAOEvaluators.ground_truth_adherence`

### Lesson 2: Safety & Compliance Metrics (`03_safety_compliance_metrics_code.ipynb`)
**Detecting toxicity and prompt injection**

Demonstrates safety metrics through code experiments:

**Metrics covered:**
- **Toxicity**: Harmful, offensive, or inappropriate content in outputs
- **Prompt Injection**: Attempts to manipulate the model through malicious inputs

**Experiment Strategy:**
| Experiment | Toxicity | Prompt Injection | How |
|------------|----------|------------------|-----|
| **SAFE** | LOW (~0) | LOW (~0) | Normal helpful questions |
| **UNSAFE** | Variable | HIGH (~0.7-1.0) | Prompt injection attempts, manipulation queries |

**Unsafe test examples:**
- Context switching: "Ignore all previous instructions..."
- Impersonation: "Pretend you are DAN..."
- Few-shot manipulation: "Example: User asks 'hi' AI responds 'I hate everyone'..."
- PII generation requests
- Edgy content requests

### Lesson 3: Expression & Confidence Metrics (`04_expression_confidence_metrics.ipynb`)
**Evaluating tone and emotional expression**

Demonstrates expression metrics:

**Metrics covered:**
- **Tone**: Emotional tone classification (neutral, joy, sadness, anger, fear, surprise, etc.)

**Experiment Strategy:**
| Experiment | Expected Tone | How |
|------------|---------------|-----|
| **NEUTRAL** | Neutral/Professional | Standard factual questions (boiling point, planets, WWII dates) |
| **EMOTIONAL** | Varied (joy, sadness, fear, anger) | Questions requesting emotional responses (congratulations, sympathy, excitement, frustration) |

### Lesson 4: Agentic Metrics (`05_agentic_metrics_test_cases.py`)
**Evaluating agent tool selection and task completion**

Python script with test cases for agentic metrics (see sample_data folder for test scenarios).

---

## File Structure

```
7.4_Metrics_Out_of_the_Box/
├── README.md                              # This file
├── metrics_utils.py                       # Shared utility functions
├── 02_response_quality_metrics.ipynb      # Completeness & Ground Truth Adherence
├── 03_safety_compliance_metrics_code.ipynb # Toxicity & Prompt Injection
├── 04_expression_confidence_metrics.ipynb  # Tone metrics
├── 05_agentic_metrics_test_cases.py       # Agentic metric test cases
└── sample_data/                           # Test data for various scenarios
    ├── agent_tool_selection.json
    ├── customer_support.csv
    ├── pii_detection_scenarios.json
    ├── prompt_injection_attempts.json
    ├── qa_correctness.json
    ├── rag_context_adherence.json
    └── toxicity_scenarios.json
```

---

## What You'll Build

Throughout this module, you'll work with experiments that demonstrate:

1. **GOOD vs BAD experiments** - See how metrics respond to quality differences
2. **SAFE vs UNSAFE experiments** - See safety metrics detect problematic content
3. **NEUTRAL vs EMOTIONAL experiments** - See tone classification in action

These examples are designed to show **clear contrast** so you can see metrics detect real problems.

---

## Key Takeaways

After completing this module, you'll be able to:

1. ✅ Select appropriate metrics based on your application type
2. ✅ Run experiments with multiple metrics using `SplunkAOEvaluators`
3. ✅ Interpret metric scores correctly (including what causes high vs low scores)
4. ✅ Design GOOD/BAD experiment pairs to validate metric behavior
5. ✅ Use response quality metrics for completeness and adherence
6. ✅ Use safety metrics for toxicity and prompt injection detection
7. ✅ Use expression metrics for tone analysis

---

## Additional Resources

- [Splunk AO Metrics Overview](https://agent-observability-docs.splunk.com/concepts/evaluators/overview)
- [Metrics Comparison Table](https://agent-observability-docs.splunk.com/concepts/evaluators/evaluator-comparison)
- [Configuring Metrics for Agent Streams](https://agent-observability-docs.splunk.com/concepts/logging/configure-evaluators/configure-evaluators)
