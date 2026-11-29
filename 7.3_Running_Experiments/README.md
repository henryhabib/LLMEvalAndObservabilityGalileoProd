# 7.3 Running Experiments

This module teaches you how to run experiments in Splunk AO to evaluate and iterate on your LLM applications. You'll learn to experiment in the playground for rapid iteration, run experiments programmatically for automation, and integrate experiments into unit tests for quality gates.

> **Splunk AO note:** "Metrics" are called **evaluators** in Splunk Agent Observability, and
> LLM-based evaluators need an LLM integration (see the root README). Scores will not match the
> videos exactly: judge models and some definitions changed. See
> [Evaluators](../MIGRATION.md#evaluators-formerly-metrics) and
> [Why your results will differ](../MIGRATION.md#why-your-results-will-differ-from-the-videos).

## Prerequisites

- Python 3.11+
- OpenAI API key
- Splunk AO API key and project
- Completed Module 7.2 (Datasets)
- A dataset created in Splunk AO (we'll also create one in this module)

## Setup

```bash
cd 7.3_Running_Experiments
pip install -r requirements.txt
```

Create a `.env` file with your credentials:
```
OPENAI_API_KEY=your_openai_key
SPLUNK_AO_API_KEY=your_splunk_ao_api_key
SPLUNK_AO_CONSOLE_URL=https://your-console-url
# Splunk Observability Cloud instead? Replace the two lines above with
# SPLUNK_AO_REALM and SPLUNK_AO_O11Y_TOKEN (see the root .env.example)
SPLUNK_AO_PROJECT=llm-experiments-course
```

## Core Concept

An **experiment** in Splunk AO runs your prompts (or application code) over a dataset, scores the outputs with metrics, and lets you compare results. Experiments are the core of evaluation-driven development.

**The Experiment Flow:**
```
Dataset (inputs) → Prompt/Code → LLM → Outputs → Metrics → Results
                                                              ↓
                                                    Compare & Iterate
```

## Lessons Overview

### Lesson 1: Playground Experiments (`01_playground_experiments.ipynb`)
**Quick iteration in the Splunk AO console**

Learn to run experiments in the Splunk AO Playground UI:
- **Step 1**: Prepare your dataset in code, upload to Splunk AO
- **Step 2**: Open Splunk AO Playground, select model (GPT-4o), configure temperature
- **Step 3**: Enter system and user prompts with `{{ input }}` variables
- **Step 4**: Connect your dataset, verify variable mapping
- **Step 5**: Add evaluation metrics (Instruction Adherence, Correctness)
- **Step 6**: Run the experiment and view results
- **Step 7**: Save experiment as "Log as Experiment"
- **Step 8**: Iterate on prompts and compare experiments

**When to use Playground vs Code:**
| Use Playground When... | Use Code When... |
|------------------------|------------------|
| Quick prompt iteration | Repeatable experiments |
| Testing ideas | CI/CD integration |
| Visual comparison | Complex application logic |
| Sharing with non-engineers | Automation |

### Lesson 2: Experiments in Code (`02_experiments_in_code.ipynb`)
**Programmatic experiments with the SDK**

Learn to run experiments using Python code:
- The `run_experiment()` function and its parameters
- Creating and using prompt templates with `create_prompt()`
- Running experiments with prompt templates
- Running experiments with **custom functions** (real application code)
- Using inline datasets (not saved to Splunk AO)
- Working with **ground truth** (expected outputs)
- Using `SplunkAOEvaluators` for metrics: `instruction_adherence`, `correctness`, `ground_truth_adherence`
  (`completeness` is a RAG evaluator, so it needs a retriever span; see 7.4)
- Simulating "bad" results with low `max_tokens`
- Using the Splunk AO OpenAI wrapper for automatic logging

### Lesson 3: Unit Test Experiments (`03_unit_test_experiments.ipynb`)
**Quality gates before merge/deploy**

Learn to integrate experiments into your testing workflow:
- The unit test pattern: run → wait → assert
- Defining quality thresholds (QUALITY_GATES)
- Creating test datasets with edge cases
- Running experiments and getting experiment names
- **Polling for metrics** with `wait_for_metrics()` function
- Using `get_experiment()` to check `aggregate_metrics`
- Asserting on metric averages
- Checking quality gates (pass/fail)
- **Complete pytest example** ready for CI/CD
- GitHub Actions workflow example
- Best practices: dataset design, threshold selection, when to run tests

## Real-World Scenario: Customer Service Bot

Throughout this module, we use a **customer service chatbot** scenario:
1. Start with a **basic prompt** (Prompt A)
2. Run experiments to discover issues
3. Iterate to an **improved prompt** (Prompt B)
4. Compare results to validate improvement

## File Structure

```
7.3_Running_Experiments/
├── README.md                          # This file
├── experiment_utils.py                # Helper utilities and sample data
├── prompt_utils.py                    # Prompt template utilities
├── 01_playground_experiments.ipynb    # Playground experiment walkthrough
├── 02_experiments_in_code.ipynb       # SDK-based experiments
└── 03_unit_test_experiments.ipynb     # Unit test integration
```

## Key Concepts

### The run_experiment() Function
```python
results = run_experiment(
    "experiment-name",           # Unique experiment name
    dataset=...,                 # Your dataset (saved or inline)
    prompt_template=...,         # OR function=...  
    metrics=[...],               # What to measure (SplunkAOEvaluators)
    project="my-project"         # Where to log
)
```

### Quality Thresholds
```python
QUALITY_GATES = {
    "instruction_adherence": 0.90,
    "correctness": 0.80,
}
```

### Polling for Results
```python
def wait_for_metrics(experiment_name, required_metrics, max_wait_seconds=300):
    while True:
        experiment = get_experiment(experiment_name=experiment_name)
        if experiment.aggregate_metrics:
            # Check if all required metrics are present
            ...
```

## Best Practices

### Controlled Comparisons
- **Change one variable at a time**: prompt OR model OR dataset, not all at once
- **Use the same dataset** when comparing prompts or models
- **Document what changed** in experiment names

### Experiment Naming
Use descriptive, consistent names:
```
{use_case}-{what_changed}-{version}

Examples:
- customer-support-basic-v1
- customer-support-branded-v2
- customer-support-gpt4-v2
```

## Next Steps

After completing this module, you'll be ready for:
- **7.4 Metrics (Out of the Box)**: Choose the right metrics for your app type
