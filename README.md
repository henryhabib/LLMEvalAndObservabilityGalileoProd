# LLM Evaluation & Observability with Splunk Agent Observability (formerly Galileo)

A course repository for learning LLM observability, evaluation, and monitoring using [Splunk Agent Observability](https://agent-observability-docs.splunk.com/) (Splunk AO), the product formerly called Galileo. This is to be used as an add-on to the course: X. This course covers everything from basic logging to advanced custom metrics and LLM-as-Judge evaluation techniques. 

> **Galileo is now Splunk Agent Observability.** The course videos show the Galileo
> SDK and console. This repo has been migrated to the new `splunk-ao` SDK, so the code
> differs from the videos in a few predictable ways:
>
> | In the videos (Galileo) | In this repo (Splunk AO) |
> |---|---|
> | `pip install galileo` | `pip install "splunk-ao[openai]"` (Python 3.11+) |
> | `from galileo import GalileoLogger, galileo_context` | `from splunk_ao import SplunkAOLogger, splunk_ao_context` |
> | `galileo.openai`, `galileo.datasets`, `galileo.experiments`, `galileo.prompts` | `splunk_ao.openai`, `splunk_ao.datasets`, `splunk_ao.experiments`, `splunk_ao.prompts` |
> | `GalileoScorers.correctness` | `SplunkAOEvaluators.correctness` |
> | `galileo.metrics.create_custom_llm_metric` / `delete_metric` | `splunk_ao.evaluators.create_custom_llm_evaluator` / `delete_evaluator` |
> | `GalileoTracingProcessor` | `SplunkAOTracingProcessor` |
> | `log_stream=` / **Log Streams** | `agent_stream=` / **Agent Streams** |
> | **Metrics** (console) | **Evaluators** (console) |
> | `GALILEO_API_KEY`, `GALILEO_PROJECT`, `GALILEO_LOG_STREAM` | `SPLUNK_AO_API_KEY` + `SPLUNK_AO_CONSOLE_URL` (or `SPLUNK_AO_REALM` + `SPLUNK_AO_O11Y_TOKEN`), `SPLUNK_AO_PROJECT`, `SPLUNK_AO_AGENT_STREAM` |
>
> **Full details:** see [MIGRATION.md](MIGRATION.md) for the motivation, every change, and troubleshooting.
>
> **Expect different numbers.** Evaluator scores, judge models and console screens differ from the
> videos. See [Why your results will differ](MIGRATION.md#why-your-results-will-differ-from-the-videos).
>
> References: the [SDK migration guide](https://github.com/splunk/splunk-ao-python/blob/main/splunk-ao-migration-tool/README.md)
> and the [quickstart](https://agent-observability-docs.splunk.com/getting-started/quickstart).

---

## 📋 Prerequisites

- Python 3.11+
- OpenAI API key
- A Splunk Agent Observability account, plus either an API key and console URL (on-premises / standalone) or a realm and access token (Splunk Observability Cloud)
- Basic understanding of LLMs and prompt engineering

---

## 🚀 Quick Start

### 1. Clone and Install Dependencies

```bash
git clone <repository-url>
cd LLMEvalAndObservabilityGalileoProd
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` in the root directory and fill it in. Splunk AO has two
deployment types, and you set the credentials for **one** of them. If you set both, the SDK
refuses to start.

**On-premises / standalone Agent Observability**

```env
OPENAI_API_KEY=your_openai_key
SPLUNK_AO_API_KEY=your_splunk_ao_api_key
SPLUNK_AO_CONSOLE_URL=https://console.your-deployment.example.com
SPLUNK_AO_PROJECT=your_project_name
SPLUNK_AO_AGENT_STREAM=your_agent_stream_name
```

- **API key:** open the user menu (top right of the console), then **API keys** > **+ Create new key**. Copy it right away, because it is shown only once.
- **Console URL:** the address in your browser when you are signed in to the console.

**Splunk Observability Cloud (SaaS)**

```env
OPENAI_API_KEY=your_openai_key
SPLUNK_AO_REALM=us1
SPLUNK_AO_O11Y_TOKEN=your_ingest_token
SPLUNK_AO_O11Y_API_TOKEN=your_api_token
SPLUNK_AO_PROJECT=your_project_name
SPLUNK_AO_AGENT_STREAM=your_agent_stream_name
```

- **Realm:** user profile > **My Profile** > **Organizations**. It also appears in your URL, as in `app.<realm>.observability.splunkcloud.com`.
- **Access tokens:** **Settings** > **Access tokens**. Creating them needs an Observability Cloud admin.
  `SPLUNK_AO_O11Y_TOKEN` uploads traces and needs **ingest** scope; `SPLUNK_AO_O11Y_API_TOKEN` handles
  projects, datasets and experiments and needs **API** scope. If they are swapped you get `401` errors
  (see [Troubleshooting](MIGRATION.md#troubleshooting)).

See [Find your organization keys](https://agent-observability-docs.splunk.com/references/faqs/find-keys) for screenshots.

### 3. Connect an LLM provider (needed for Section 7 evaluators)

LLM-based evaluators such as Correctness, Completeness, Instruction Adherence and your own
LLM-as-a-judge evaluators only score experiments after Splunk AO has an LLM integration. Without it,
experiments still run but those scores never appear, and `wait_for_metrics` in 7.3 times out.

- **Splunk Observability Cloud:** main menu > **Agent Observability** > **Integrations** > **+ Add Integration**, choose OpenAI and paste your OpenAI API key.
- **On-premises:** user profile (top right) > **Integrations** > **+ Add Integration**.

See [Set up an LLM integration](https://agent-observability-docs.splunk.com/concepts/evaluators/overview#set-up-an-llm-or-decision-model-integration).

### 4. Verify Setup

```bash
python "5.2_Environment Setup/galileo_setup.py"
```

---

## 📚 Course Structure

### Section 5: Environment Setup

| Module | Description |
|--------|-------------|
| **5.2 Environment Setup** | Initial configuration of Splunk AO and OpenAI credentials |

### Section 6: Logging & Observability

| Module | Description |
|--------|-------------|
| **6.2 Logging an Agent** | Core logging concepts: sessions, traces, spans, decorators |
| **6.3 Applications of Logging** | Practical scripts for generating diverse logs |

### Section 7: Evaluation & Experiments

| Module | Description |
|--------|-------------|
| **7.2 Datasets and Eval Data** | Creating and structuring evaluation datasets |
| **7.3 Running Experiments** | Playground, code-based, and unit test experiments |
| **7.4 Metrics Out of the Box** | Built-in quality, safety, and expression metrics |
| **7.5 Custom Metrics (Deterministic)** | Code-based metrics with Python |
| **7.6 Custom Metrics (LLM Judge)** | LLM-as-Judge for nuanced evaluation |

---

## 📖 Module Details

### 5.2 Environment Setup
*Initial configuration and connection verification*

- Loading environment variables
- Initializing SplunkAOLogger
- Creating your first session, trace, and span

---

### 6.2 Logging an Agent
*Instrument LLM agents with full observability*

**Lessons:**
1. **Manual Logging Basics** - SplunkAOLogger fundamentals
2. **Span Types & Metadata** - LLM, Tool, Retriever, and Workflow spans
3. **The @log Decorator** - Quick function instrumentation
4. **Splunk AO OpenAI SDK** - Automatic logging with zero config

**Key Concepts:**
```
Session (user conversation)
└── Trace (single Q&A)
    ├── LLM Span (model call)
    ├── Tool Span (function execution)
    └── Retriever Span (RAG operation)
```

---

### 6.3 Applications of Logging
*Generate real logs for dashboard practice*

**Scripts:**
- `01_simulated_llm_calls.py` - Simulated logs without API costs
- `02_real_agent_calls real.py` - Real agent with OpenAI Agents SDK
- `03_diverse_log_generator.py` - Varied token counts and question types

---

### 7.2 Datasets and Structuring Eval Data
*Your source of truth for evaluations*

**Lessons:**
1. **UI vs Code Dataset Creation** - When to use Console vs SDK
2. **Schema Design** - Patterns for Q&A, classification, RAG, agents
3. **Metadata for Analysis** - Slicing and debugging strategies
4. **Version History** - Tracking dataset evolution

**Sample Data Included:** Customer support, Q&A, classification, RAG datasets

---

### 7.3 Running Experiments
*Evaluate and iterate on LLM applications*

**Lessons:**
1. **Playground Experiments** - Quick iteration in Splunk AO UI
2. **Experiments in Code** - Programmatic experiments with SDK
3. **Unit Test Experiments** - Quality gates for CI/CD

**Experiment Flow:**
```
Dataset → Prompt/Code → LLM → Outputs → Metrics → Compare & Iterate
```

---

### 7.4 Metrics Out of the Box
*Built-in metrics for common evaluation needs*

**Metric Categories:**
| Category | Metrics |
|----------|---------|
| **Response Quality** | Correctness, Completeness, Ground Truth Adherence |
| **Safety & Compliance** | Toxicity, Prompt Injection Detection |
| **Expression** | Tone (neutral, joy, anger, etc.) |

**Lessons:**
1. Response Quality Metrics - Completeness, ground truth adherence
2. Safety & Compliance Metrics - Toxicity, prompt injection
3. Expression & Confidence Metrics - Tone classification

---

### 7.5 Custom Metrics (Deterministic)
*Code-based metrics for domain-specific evaluation*

**Lessons:**
1. **Local Metrics Basics** - Word count, greeting detection
2. **Registered Metrics** - Org-wide reusable metrics
3. **Composite Metrics** - Combining metrics with conditional logic

**When to Use:**
| Code-Based | LLM-as-Judge |
|------------|--------------|
| Fast (ms) | Slower (API calls) |
| Free | Costs per eval |
| 100% deterministic | May vary |
| Format checks, keywords | Semantic quality, tone |

---

### 7.6 Custom Metrics (LLM Judge)
*Nuanced, context-aware evaluation with LLMs*

**Lessons:**
1. **Creating LLM Judge Metrics** - Console-based creation
2. **Prompt Engineering** - Crafting effective evaluation prompts
3. **LLM Judge in Code** - Programmatic metric creation

**Output Types:**
- `boolean` - Compliance gates
- `categorical` - Classification
- `discrete` - Quality ratings (1-5, 1-10)
- `percentage` - Confidence scores
- `count` - Occurrence counting

---

## 📁 Repository Structure

```
LLMEvalAndObservabilityGalileoProd/
├── README.md                           # This file
├── requirements.txt                    # All dependencies
├── .env                                # Your credentials (not committed)
│
├── 5.2_Environment Setup/
│   └── galileo_setup.py                # Setup verification script
│
├── 6.2_Logging_an_Agent/
│   ├── 01_manual_logging_basics.ipynb
│   ├── 02_span_types_and_metadata.ipynb
│   ├── 03_log_decorator.ipynb
│   └── 04_galileo_openai_sdk.ipynb
│
├── 6.3_Applications_of_Logging/
│   ├── 01_simulated_llm_calls.py
│   ├── 02_real_agent_calls real.py
│   ├── 03_diverse_log_generator.py
│   └── logging_utils.py
│
├── 7.2_Datasets_and_Eval_Data/
│   ├── 01_dataset_creation_ui_vs_code.ipynb
│   ├── 02_dataset_schema_design.ipynb
│   ├── 03_metadata_for_analysis.ipynb
│   ├── 04_version_history.ipynb
│   └── sample_data/
│
├── 7.3_Running_Experiments/
│   ├── 01_playground_experiments.ipynb
│   ├── 02_experiments_in_code.ipynb
│   └── 03_unit_test_experiments.ipynb
│
├── 7.4_Metrics_Out_of_the_Box/
│   ├── 02_response_quality_metrics.ipynb
│   ├── 03_safety_compliance_metrics_code.ipynb
│   ├── 04_expression_confidence_metrics.ipynb
│   └── sample_data/
│
├── 7.5_Custom_Metrics_Deterministic/
│   ├── 01_local_metrics_basics.ipynb
│   ├── 02_registered_metrics.ipynb
│   └── 04_composite_metrics.ipynb
│
└── 7.6_Custom_Metrics_LLM_Judge/
    ├── 01_creating_llm_judge_metrics.ipynb
    ├── 02_llm_judge_prompt_engineering.ipynb
    └── 03_creating_llm_judge_metrics_in_code.ipynb
```

---

## 🛠️ Key Dependencies

| Package | Purpose |
|---------|---------|
| `splunk-ao[openai]` | Splunk Agent Observability SDK with OpenAI integration |
| `openai-agents` | OpenAI Agents SDK (agent examples in 6.2, 6.3, 7.4) |
| `openai` | OpenAI API client |
| `python-dotenv` | Environment variable management |
| `pandas` | Data manipulation |
| `scikit-learn` | ML utilities for metrics |
| `sentence-transformers` | Embedding-based evaluation |
| `pytest` | Unit testing experiments |

---

## 🔗 Resources

- [Splunk Agent Observability Documentation](https://agent-observability-docs.splunk.com/)
- [Quickstart: log your first trace](https://agent-observability-docs.splunk.com/getting-started/quickstart)
- [Splunk AO Python SDK](https://github.com/splunk/splunk-ao-python)
- [Galileo → Splunk AO migration guide](https://github.com/splunk/splunk-ao-python/blob/main/splunk-ao-migration-tool/README.md)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

---

## 📝 License

This project is for educational purposes as part of the Udemy course on LLM Observability and Splunk AO.

---

## 🤝 Contributing

Feel free to open issues or submit pull requests for improvements to the course materials.
