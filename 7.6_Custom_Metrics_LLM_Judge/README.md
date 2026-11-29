# 7.7 Custom Metrics (LLM-as-Judge)

## Building Domain-Specific LLM Evaluators

> **Splunk AO note:** "Metrics" are called **evaluators** in Splunk Agent Observability, and
> LLM-based evaluators need an LLM integration (see the root README). Scores will not match the
> videos exactly: judge models and some definitions changed. See
> [Evaluators](../MIGRATION.md#evaluators-formerly-metrics) and
> [Why your results will differ](../MIGRATION.md#why-your-results-will-differ-from-the-videos).

This is one of the most important modules in the course. LLM-as-Judge metrics use large language models to evaluate AI outputs, enabling nuanced, context-aware evaluation that goes beyond simple rule-based checking.

---

## Prerequisites

- Python 3.11+
- OpenAI API key
- Splunk AO API key and project
- Completed Module 7.5 (Custom Metrics - Deterministic)
- Understanding of prompt engineering basics

## Setup

```bash
cd 7.7_Custom_Metrics_LLM_Judge
pip install -r requirements.txt
```

Create a `.env` file:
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

**LLM-as-Judge** uses a language model as an evaluator. Instead of code rules, you write a **judge prompt** that instructs the LLM how to score responses.

```
┌──────────────────────┐
│   Response to Eval   │─────┐
└──────────────────────┘     │
                              ▼
                    ┌─────────────────┐
                    │   Judge Prompt  │
                    │   + Rubric      │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   LLM Judge     │
                    │   (GPT-4, etc)  │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Score + Reason │
                    └─────────────────┘
```

---

## Output Types

Splunk AO supports multiple output types for LLM-as-Judge metrics via `OutputTypeEnum`:

| Output Type | Description | Use Case |
|-------------|-------------|----------|
| **boolean** | True/False | Compliance gates, binary decisions |
| **categorical** | Fixed set of labels | Classification, taxonomy |
| **discrete** | Integer scale (1-5, 1-10) | Quality ratings |
| **percentage** | 0-100% | Confidence, coverage |
| **count** | Integer | Counting occurrences |

---

## Lessons Overview

### Lesson 1: Creating LLM Judge Metrics (`01_creating_llm_judge_metrics.ipynb`)
**Understanding LLM-as-Judge through the Splunk AO console**

A conceptual guide explaining how to create LLM-as-Judge metrics via the Splunk AO UI:

**Key concepts covered:**
- What is LLM-as-Judge: Using an LLM to evaluate another LLM's outputs
- **Judge Prompt Anatomy**: Template variables (`{input}`, `{output}`, `{reference}`, `{target}`, `{context}`, `{tools}`) that let judges access evaluation data
- **Output Types**: Boolean, Categorical, Discrete, Percentage, Count
- **UI vs Code**: When to use Splunk AO console vs Python SDK

**Best practices:**
- Provide specific, measurable criteria
- Include examples of good and bad outputs
- Test with diverse inputs

### Lesson 2: LLM Judge Prompt Engineering (`02_llm_judge_prompt_engineering.ipynb`)
**Crafting effective evaluation prompts**

A comprehensive guide to writing judge prompts:

**The Template Variable System:**
| Variable | Description | Always Available |
|----------|-------------|------------------|
| `{input}` | User's input/query | ✅ Yes |
| `{output}` | LLM's response | ✅ Yes |
| `{reference}` | Optional expected answer | ❌ Dataset-dependent |
| `{target}` | Synonym for reference | ❌ Dataset-dependent |
| `{context}` | RAG retrieved documents | ❌ Pipeline-dependent |
| `{tools}` | Available tools (agents) | ❌ Agent-dependent |

**Complete Prompt Pattern:**
1. **Role Definition**: "You are an expert evaluator..."
2. **Task Description**: What you're evaluating
3. **Template Variables**: `{input}`, `{output}`, etc.
4. **Evaluation Criteria**: Specific, measurable criteria
5. **Scoring Instructions**: Output format (scale, categories)
6. **Examples** (optional): Few-shot for consistency

**Output Type Guidance:**
- **Boolean**: Compliance checks, quality gates
- **Categorical**: Classification, sentiment, tone
- **Discrete**: Quality ratings on fixed scale
- **Percentage**: Coverage, completeness
- **Count**: Countable items in output

### Lesson 3: Creating LLM Judge Metrics in Code (`03_creating_llm_judge_metrics_in_code.ipynb`)
**Building custom judges with the Python SDK**

Learn to create LLM-as-Judge metrics programmatically using `create_custom_llm_evaluator`:

**Key imports:**
```python
from splunk_ao.resources.models import OutputTypeEnum
from splunk_ao.evaluators import create_custom_llm_evaluator
```

**Five complete examples:**

1. **Boolean Metric - Helpfulness Detector**
   - Detects if response is helpful
   - Returns True/False

2. **Categorical Metric - Tone Classifier**
   - Categories: "Professional", "Casual", "Rude"
   - Returns exact category match

3. **Discrete Metric - Quality Scorer**
   - Scale: 1-5
   - Clear rubric for each score level

4. **Percentage Metric - Question Coverage**
   - How much of the question was addressed
   - Returns 0-100%

5. **Count Metric - Action Item Counter**
   - Counts specific deliverables in response
   - Returns integer

**SDK Function:**
```python
create_custom_llm_evaluator(
    name="My Metric Name",
    judge_prompt=judge_prompt_template,
    output_type=OutputTypeEnum.boolean,  # categorical, discrete, percentage, count
    min_score=1,  # For discrete
    max_score=5,  # For discrete
    categories=["Cat1", "Cat2"],  # For categorical
)
```

---

## 🖥️ Console Activities

Several tasks happen in the Splunk AO console:

| Task | Where |
|------|-------|
| Creating LLM-as-Judge metrics | Console → Metrics → Create |
| Configuring output types | Metric creation wizard |
| Setting number of judges | Metric settings |
| Enabling step-by-step reasoning | Metric settings |
| Viewing version history | Metric detail page |
| Testing metrics | Metric → Test tab |

---

## Key Splunk AO Features for LLM-as-Judge

1. **Output Type Selection** - Choose Boolean, Categorical, Discrete, Percentage, or Count
2. **Number of Judges** - Run multiple LLM evaluations for reliability
3. **Step-by-Step Reasoning** - Get explanations for scores
4. **Ground Truth Integration** - Compare to expected outputs via `{reference}` variable
5. **Version History** - Track changes to judge prompts
6. **Testing Interface** - Validate before deploying

---

## File Structure

```
7.7_Custom_Metrics_LLM_Judge/
├── README.md                                    # This file
├── llm_judge_utils.py                           # Utility functions
├── 01_creating_llm_judge_metrics.ipynb          # UI-based metric creation guide
├── 02_llm_judge_prompt_engineering.ipynb        # Judge prompt design patterns
└── 03_creating_llm_judge_metrics_in_code.ipynb  # SDK-based metric creation
```

---

## What You'll Build

1. **Helpfulness Judge** - Boolean metric for customer support
2. **Tone Classifier** - Categorical (Professional/Casual/Rude)
3. **Quality Scorer** - 1-5 discrete scale for response quality
4. **Question Coverage** - Percentage metric for completeness
5. **Action Item Counter** - Count metric for specific items

---

## Additional Resources

- [How LLM-as-Judge is Calculated](https://agent-observability-docs.splunk.com/concepts/evaluators/how-llm-as-judge-evaluators-are-calculated)
- [Custom LLM Metrics UI](https://agent-observability-docs.splunk.com/concepts/evaluators/custom-evaluators/custom-evaluators-ui-llm)
- [CLHF for Metric Improvement](https://agent-observability-docs.splunk.com/concepts/evaluators/autotune-llm-as-a-judge-evaluators)

---

## Key Takeaways

After completing this module, you'll be able to:

1. ✅ Create LLM-as-Judge metrics via UI and code
2. ✅ Use template variables (`{input}`, `{output}`, `{reference}`, etc.)
3. ✅ Choose the right output type for your use case
4. ✅ Design effective judge prompts with clear rubrics
5. ✅ Build all five metric types: boolean, categorical, discrete, percentage, count
6. ✅ Use `create_custom_llm_evaluator` SDK function
