# 7.2 Datasets and Structuring Eval Data

This section teaches you how to create, structure, and manage evaluation datasets in Splunk AO. By the end, you'll understand the different ways to create datasets, how to design schemas for various app types, how to use metadata effectively, and how to work with version history.

## Prerequisites

- Python 3.11+
- OpenAI API key (for some examples)
- Splunk AO API key and project

## Setup

```bash
cd 7.2_Datasets_and_Eval_Data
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

## Core Concept

A **dataset** in Splunk AO is your source of truth for evaluations. Each row contains:
- **Input**: What goes into your LLM app (text, JSON, structured prompts)
- **Output** (Reference Output): The expected or "ground truth" response
- **Metadata**: Additional fields for slicing and analysis

Think of datasets as test cases for your LLM application. Good datasets lead to meaningful experiments.

## Lessons Overview

### Lesson 1: Dataset Creation - UI vs Code (`01_dataset_creation_ui_vs_code.ipynb`)
**When to use the Console vs SDK for dataset creation**

Learn the two primary ways to create datasets:
- **Console (UI)**: Quick edits, visual inspection, small datasets, manual entry
- **SDK (Code)**: Bulk operations, automation, pipeline integration, large datasets
- Creating datasets from lists of dictionaries
- Creating datasets from Pandas DataFrames
- Importing from CSV files with column mapping
- Listing and retrieving datasets programmatically
- When to use each approach

### Lesson 2: Designing Dataset Schemas (`02_dataset_schema_design.ipynb`)
**Schema patterns for different LLM app types**

The right schema depends on your app type:
- **Plain LLM Q&A**: Simple text input/output with category and difficulty metadata
- **Classification Tasks**: Input text, output labels with confidence and rationale, expected_labels metadata
- **RAG Applications**: Questions, context, expected citations, corpus_slice metadata
- **Agent Workflows**: Structured input (goal, constraints, context), structured output (expected_status, expected_actions, expected_final_state)

### Lesson 3: Metadata for Analysis (`03_metadata_for_analysis.ipynb`)
**Using metadata to slice, dice, and debug**

Metadata is your secret weapon for understanding failures:
- Why metadata matters: turning "the model is failing" into "the model fails on X"
- Essential metadata categories: difficulty, domain, intent, language, customer_tier, is_edge_case, source, policy_sensitive
- Building metadata-rich datasets
- Best practices: plan before collecting, use consistent values, include source field, flag synthetic data

### Lesson 4: Version History & Evolution (`04_version_history.ipynb`)
**Dataset versioning for regression testing**

Datasets evolve. Versions help you track changes:
- How Splunk AO handles dataset versions automatically
- Creating initial datasets (Version 1)
- Adding rows to datasets to create new versions
- Using `dataset.add_rows()` for updates
- Tracking which dataset version was used in each experiment

## Sample Data

The `sample_data/` folder contains example files for import exercises:
- `customer_support.csv` - Customer support tickets with input/output columns
- `qa_dataset.json` - Q&A pairs in JSON format
- `classification_data.csv` - Text classification examples
- `rag_questions.json` - RAG evaluation dataset

## File Structure

```
7.2_Datasets_and_Eval_Data/
├── README.md                          # This file
├── dataset_utils.py                   # Helper utilities for dataset creation
├── prompt_utils.py                    # Prompt-related utilities
├── 01_dataset_creation_ui_vs_code.ipynb  # UI vs SDK dataset creation
├── 02_dataset_schema_design.ipynb        # Schema patterns by app type
├── 03_metadata_for_analysis.ipynb        # Metadata for slicing and debugging
├── 04_version_history.ipynb              # Dataset versioning
└── sample_data/                          # Sample data files for practice
    ├── classification_data.csv
    ├── customer_support.csv
    ├── qa_dataset.json
    └── rag_questions.json
```

## The Bigger Picture

This lesson is part of the **Evaluation-Driven Development** workflow:

```
┌──────────────────────────────────────────────────────────────┐
│                    The Evaluation Loop                        │
│                                                               │
│   [Dataset] ──▶ [Prompt Template] ──▶ [Run Experiment]       │
│       ▲                                      │                │
│       │                                      ▼                │
│       │                              [Inspect Metrics]        │
│       │                                      │                │
│       └──────────── [Improve] ◀──────────────┘                │
│                                                               │
│   This module focuses on the [Dataset] component.             │
└──────────────────────────────────────────────────────────────┘
```

Datasets are the foundation. Get them right, and your experiments will be meaningful.
