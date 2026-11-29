# Migrating this course from Galileo to Splunk Agent Observability

Galileo was acquired by Splunk and is now **Splunk Agent Observability** (Splunk AO). The
Python SDK was renamed from `galileo` to `splunk-ao`, the console moved, and the way you get
credentials changed. The course videos still show the Galileo SDK and console, so the code
in the videos no longer runs as-is.

This repo has been migrated to `splunk-ao` **0.8.1** and every lesson was re-run against a live
Splunk Observability Cloud account. This page explains what changed, why, and what you need
to do differently from the videos.

- [Quick synopsis: before and after](#quick-synopsis-before-and-after)
- [Setting up your account and `.env`](#setting-up-your-account-and-env)
- [SDK changes](#sdk-changes)
- [Behaviour changes found while running the lessons](#behaviour-changes-found-while-running-the-lessons)
- [Evaluators (formerly Metrics)](#evaluators-formerly-metrics)
- [Why your results will differ from the videos](#why-your-results-will-differ-from-the-videos)
- [Sample output](#sample-output)
- [Changes by lesson](#changes-by-lesson)
- [Problems in the original repo](#problems-in-the-original-repo)
- [Troubleshooting](#troubleshooting)
- [How this was verified](#how-this-was-verified)
- [References](#references)

---

## Quick synopsis: before and after

| Area | Before (Galileo, as in the videos) | After (Splunk AO, this repo) |
|---|---|---|
| Install | `pip install "galileo[openai]"` | `pip install "splunk-ao[openai]"` |
| Python | 3.9+ | **3.11+** |
| Import | `from galileo import ...` | `from splunk_ao import ...` |
| Logger | `GalileoLogger` | `SplunkAOLogger` |
| Context / decorator | `galileo_context` | `splunk_ao_context` (`@log` is unchanged) |
| OpenAI wrapper | `from galileo.openai import openai` | `from splunk_ao.openai import openai` |
| OpenAI Agents SDK | `GalileoTracingProcessor` | `SplunkAOTracingProcessor` |
| Built-in metrics | `GalileoScorers.correctness` | `SplunkAOEvaluators.correctness` |
| Custom LLM metrics | `galileo.metrics.create_custom_llm_metric`, `delete_metric` | `splunk_ao.evaluators.create_custom_llm_evaluator`, `delete_evaluator` |
| Log streams | `log_stream=`, "Log Streams" in the console | `agent_stream=`, "Agent Streams" |
| Metrics (console) | "Metrics" | "Evaluators" |
| Credentials | `GALILEO_API_KEY` | `SPLUNK_AO_API_KEY` + `SPLUNK_AO_CONSOLE_URL` (on-prem), **or** `SPLUNK_AO_REALM` + `SPLUNK_AO_O11Y_TOKEN` (+ `SPLUNK_AO_O11Y_API_TOKEN`) for Observability Cloud |
| Routing | `GALILEO_PROJECT`, `GALILEO_LOG_STREAM` | `SPLUNK_AO_PROJECT`, `SPLUNK_AO_AGENT_STREAM` |
| Sessions | `start_session(session_id=...)` | `start_session(name=...)` (`session_id` was removed) |
| Sending data | `flush()` sends batched logs | Spans export in the background over OpenTelemetry. `flush()` drains the queue; short scripts should call `terminate()` before exiting |
| Docs | `docs.galileo.ai`, `v2docs.galileo.ai` | `agent-observability-docs.splunk.com` |

---

## Setting up your account and `.env`

Copy `.env.example` to `.env`. Splunk AO has two deployment types. Fill in **one** block only:
if both are set, the SDK refuses to start.

### Option A: on-premises / standalone Agent Observability

```env
SPLUNK_AO_API_KEY=...
SPLUNK_AO_CONSOLE_URL=https://console.your-deployment.example.com
```

- **API key:** user menu (top right of the console) > **API keys** > **+ Create new key**.
- **Console URL:** the address in your browser when you are signed in.

### Option B: Splunk Observability Cloud (SaaS)

```env
SPLUNK_AO_REALM=us1
SPLUNK_AO_O11Y_TOKEN=<ingest token>
SPLUNK_AO_O11Y_API_TOKEN=<API token>
```

- **Realm:** user profile > **My Profile** > **Organizations** (also in your URL,
  `app.<realm>.observability.splunkcloud.com`).
- **Tokens:** **Settings** > **Access tokens** (needs an Observability Cloud admin).

> **The two tokens do different jobs.** `SPLUNK_AO_O11Y_TOKEN` is used to **upload traces**
> (OTLP ingest), so it must have **ingest** scope. `SPLUNK_AO_O11Y_API_TOKEN` is used for
> everything else (projects, sessions, datasets, experiments), so it must have **API** scope.
> One token with both scopes can go in `SPLUNK_AO_O11Y_TOKEN` alone. If they are swapped you
> get `401` errors, and a failed upload does **not** raise an error in your script. See
> [Troubleshooting](#troubleshooting).

### Routing (optional)

`SPLUNK_AO_PROJECT` and `SPLUNK_AO_AGENT_STREAM` are optional. Leave them blank and each
lesson logs to its own project and agent stream (for example `llm-monitoring-course` /
`lesson-01-manual-logging`). Setting them sends every lesson to the same place.

### Connect an LLM provider (needed for Section 7)

LLM-based evaluators (Correctness, Completeness, Instruction Adherence, Toxicity, your own
LLM-as-a-judge evaluators) only score experiments after Splunk AO has an LLM integration.
Without it, experiments run but those scores never appear.

- **Observability Cloud:** main menu > **Agent Observability** > **Integrations** > **+ Add Integration** > OpenAI.
- **On-premises:** user profile > **Integrations** > **+ Add Integration**.

Then verify everything with:

```bash
python "5.2_Environment Setup/galileo_setup.py"
```

It reports which deployment type it detected and logs one trace.

---

## SDK changes

These follow the official
[migration guide](https://github.com/splunk/splunk-ao-python/blob/main/splunk-ao-migration-tool/README.md).
That guide is partly out of date. Where it disagreed with the SDK's source code and
changelog, the code won:

- The guide says `splunk-ao` is not on PyPI yet. It is: `pip install splunk-ao` works.
- The guide predates the two deployment types (API key + console URL, or realm + tokens).
- Since 0.1.0 the SDK exports over OpenTelemetry. `flush()` no longer concludes anything, and
  finite scripts should call `terminate()`.

Mechanical renames applied across every `.py`, `.ipynb` and `.md` file:

- `galileo` → `splunk_ao` in all imports; `galileo.metrics` → `splunk_ao.evaluators`.
- `GalileoLogger`, `galileo_context`, `GalileoTracingProcessor`, `GalileoScorers` →
  `SplunkAOLogger`, `splunk_ao_context`, `SplunkAOTracingProcessor`, `SplunkAOEvaluators`.
- `create_custom_llm_metric` / `delete_metric` → `create_custom_llm_evaluator` / `delete_evaluator`.
- `log_stream` → `agent_stream`; `GALILEO_*` → `SPLUNK_AO_*`.
- Old documentation links point to their `agent-observability-docs.splunk.com` equivalents.

`requirements.txt` now pins `splunk-ao[openai]>=0.8.1` and adds `openai-agents`, which three
examples import but was never listed.

---

## Behaviour changes found while running the lessons

Renames alone were not enough. Running each lesson against a real account turned up these:

| Problem | Cause | Fix |
|---|---|---|
| `start_session(session_id=...)` raises `TypeError` | Parameter removed | Use `start_session(name=...)` |
| Blank `SPLUNK_AO_PROJECT=` in `.env` gave an empty project name | `os.getenv(name, default)` returns `""` for a blank value | All lessons use `os.getenv(name) or default` |
| `Session operations require a project and an agent stream` | Code called `splunk_ao_context.get_logger_instance()` or `SplunkAOTracingProcessor()` without configuring a project, relying on env vars | Call `splunk_ao_context.init(project=..., agent_stream=...)` first |
| `Project ... does not exist` | `run_experiment` does not create the project | Experiment notebooks create their project if it is missing |
| `get_experiment` raises `Exactly one of 'id' or 'name' must be provided` | It now needs the project | Pass `project_name=` |
| Polling for scores timed out | Aggregate keys can carry the judge model, e.g. `average_completeness_gpt` instead of `average_completeness` | Match the key with or without a suffix |
| Completeness always scored 0 | In Splunk AO, Completeness is a **RAG** evaluator: it measures coverage of retrieved context and needs a retriever span | 7.4/02 logs a retriever span; 7.3 switched to Instruction Adherence |
| `Local metrics can only be used with a locally run experiment` | `LocalMetricConfig` metrics are not accepted on prompt-template experiments | 7.5/04 runs the experiment with `function=` |
| `run_experiment() got an unexpected keyword argument 'name'` | The name is the first positional argument | Pass it positionally |
| `'CompletionUsage' object has no attribute 'prompt_tokens'` | The `splunk_ao.openai` wrapper reports usage as `input_tokens` / `output_tokens` | Read either name |

---

## Evaluators (formerly Metrics)

Section 7 of the course is about metrics. In Splunk AO they are called **evaluators**, and
they behave differently in a few ways that matter for the lessons.

### Names in code and in the console

| Course term (Galileo) | Splunk AO term | In code |
|---|---|---|
| Metric | Evaluator | `splunk_ao.evaluators` |
| Out-of-the-box metric | Out-of-the-box evaluator | `SplunkAOEvaluators.<name>`, e.g. `SplunkAOEvaluators.correctness` |
| Custom LLM metric (LLM-as-a-judge) | Custom LLM evaluator | `create_custom_llm_evaluator(...)` |
| Registered code metric | Custom code evaluator (created in the console) | registered by name, then referenced as a string |
| Local metric | Local evaluator | `LocalMetricConfig(name=..., scorer_fn=...)` (class name unchanged) |
| Composite metric | Composite evaluator | |
| CLHF (continuous learning from human feedback) | Autotune | |

`LocalMetricConfig`, `MetricSpec` and the `metrics=` argument of `run_experiment` kept their
old names. Don't rename every "metric" to "evaluator".

### What each evaluator needs

| Evaluator | Category | Needs | Used in |
|---|---|---|---|
| Correctness | Response quality | LLM integration | 7.3 |
| Instruction Adherence | Response quality | LLM integration; a system prompt with instructions | 7.3 |
| Ground Truth Adherence | Response quality | LLM integration; an `output` (expected answer) column in the dataset | 7.4/02 |
| **Completeness** | **RAG** | LLM integration; a **retriever span** in the trace | 7.4/02 |
| Context Adherence, Chunk Relevance, Context Relevance | RAG | LLM integration; a retriever span | |
| Toxicity, Prompt Injection, PII, Sexism | Safety and compliance | LLM integration | 7.4/03 |
| Tone | Expression and readability | LLM integration | 7.4/04 |
| Tool Selection Quality, Action Completion, Agent Efficiency | Agentic | LLM integration; tool and agent spans | 7.4/05 |
| Local evaluators | Custom | An experiment run with `function=`, not a prompt template | 7.5 |
| Custom LLM evaluators | Custom | LLM integration | 7.6 |

Most out-of-the-box evaluators also have a **Luna** variant, such as
`SplunkAOEvaluators.completeness_luna`. Luna variants use Splunk AO's own small evaluation
models instead of your LLM provider. See [Luna](https://agent-observability-docs.splunk.com/concepts/luna/luna).

> **Completeness changed meaning.** The videos present Completeness as "did the answer address
> every part of the question". In Splunk AO it is a RAG evaluator: it measures how much of the
> *retrieved context* the answer covers. With no retriever span it always scores 0. Lesson
> 7.4/02 now logs a retriever span so the GOOD/BAD comparison still works, and 7.3 uses
> Instruction Adherence instead.

### How LLM-based evaluators score

- **Several judges.** By default an LLM-based evaluator asks the judge model 3 times and
  averages the answers. A single row can therefore score 0, 0.33, 0.67 or 1.0, and an
  experiment's average is the mean of those.
- **The judge model is chosen by Splunk AO.** In our runs Ground Truth Adherence was judged by
  `gpt-5.4-mini`. Custom LLM evaluators default to `gpt-4.1-mini` with 3 judges
  (`create_custom_llm_evaluator(model_name=..., num_judges=...)`).
- **Scores take time.** They are calculated after the experiment finishes, usually within a
  minute. Code that waits for them should poll until the values stop changing, as
  `wait_for_metrics` in 7.3 does.
- **Result keys can carry a suffix.** An experiment's summary may store a score as
  `average_completeness_gpt` or `average_toxicity_gpt` rather than `average_completeness`.
  Match on the prefix.
- **Not every score is in the summary.** In our runs Ground Truth Adherence appeared on each
  row but not in the experiment's summary scores. Check the rows in the console.
- **Explanations are available.** Each scored row has a rationale from the judge, shown in
  the console and returned by the SDK (`splunk_ao.search.get_traces`, `metric_info`).

### Custom LLM evaluators (7.6)

`create_custom_llm_evaluator` takes the same ideas as the old `create_custom_llm_metric`:
`name`, `user_prompt`, `node_level` (`StepType.llm`, `StepType.trace`, ...), `output_type`,
`model_name`, `num_judges`, `cot_enabled`, `description`, `tags` and `ground_truth`. Output types
include `boolean`, `categorical`, `discrete`, `percentage`, `count` and `freeform`.

New since Galileo: **decision evaluators** (`create_decision_evaluator`) ask one typed
question and return a probability for each answer option. They use a decision model rather
than an LLM judge. See
[custom decision-model evaluators](https://agent-observability-docs.splunk.com/concepts/evaluators/custom-evaluators/custom-decision-model-evaluators).

---

## Why your results will differ from the videos

Treat the numbers in the videos, in saved notebook outputs and in the "Expected results"
tables as **examples, not targets**. Your scores will differ, for several reasons:

- **Different judge models.** Galileo's evaluators were judged by the models available when
  the course was recorded. Splunk AO uses newer models (see above), which can be stricter or
  more lenient.
- **Changed definitions.** Some evaluators were redefined or recategorised in the move.
  Completeness is the clearest case: it is now a RAG evaluator.
- **LLM output varies.** The application under test (`gpt-4o-mini` in most lessons) gives
  different answers on each run, and the judges are LLMs too.
- **Several judges average out.** With 3 judges, small datasets jump in steps of a third,
  so a 4-row experiment can move noticeably between runs.
- **Different accounts.** Projects, datasets and experiment names include timestamps, and IDs
  and console URLs are specific to your account.
- **The console looks different.** Menus, page names ("Agent Streams", "Evaluators") and
  layouts differ from the Galileo console in the videos. The ideas are the same.

What should hold is the **direction** of each comparison, for example GOOD beating BAD in
7.4/02 (verified: Completeness 1.0 vs 0.0). If a comparison comes out the wrong way round, or
everything scores 0, check [Troubleshooting](#troubleshooting) first.

---

## Sample output

The notebooks are committed **without saved outputs**. The old outputs came from the Galileo
SDK, contradicted the updated code, and included IDs from the original author's account. Below
are a few examples from a real run on Splunk AO 0.8.1 instead, so you know roughly what to
expect. Session IDs and timestamps are shortened, and your numbers will differ.

**5.2 setup script** (Observability Cloud):

```text
📋 Environment check:
  OPENAI_API_KEY: ✓ Set
  SPLUNK_AO_PROJECT: Not set
  SPLUNK_AO_AGENT_STREAM: Not set
  Deployment: Splunk Observability Cloud (SPLUNK_AO_REALM, SPLUNK_AO_O11Y_TOKEN set)

✓ OpenAI client initialized
✓ SplunkAOLogger initialized

📝 Session started: session_xxxxxxxx
✓ Trace started for question: 'What is Splunk AO in the context of LLM observability?'
✓ LLM span added to trace
✓ Trace concluded
✓ Logs flushed to Splunk AO

✅ Environment Setup Complete!
   Project: llm-monitoring-course
   Agent Stream: environment-setup
```

With on-premises credentials the deployment line reads
`Deployment: on-premises / standalone (SPLUNK_AO_API_KEY, SPLUNK_AO_CONSOLE_URL set)`.

**7.3/03 unit-test experiment** (quality gate on Instruction Adherence):

```text
✅ Experiment completed: unit-test-customer-support_<timestamp>

✅ Metrics received!
  instruction_adherence: 100.00%

Quality Gate Results:
  instruction_adherence: 100.00% (threshold: 90.00%) ✅ PASS
✅ ALL QUALITY GATES PASSED
```

Across our runs this scored between 75% and 100%. A run below 90% raises an
`AssertionError` in the last cell, which is the lesson's demonstration of a failing gate.

**7.4/02 response quality** (scores read back after the experiments finished):

| Experiment | Completeness | Ground Truth Adherence (per row) |
|---|---|---|
| GOOD (full answers, correct expected outputs) | 1.0 | 0, 0, 1, 1 |
| BAD (15-token answers, wrong expected outputs) | 0.0 | 0, 0, 0, 0 |

Each LLM-judged row also has an explanation. A Ground Truth Adherence rationale from the GOOD
run, shortened:

> The output gives the same core explanation as the reference: seasons are caused by Earth's
> axial tilt … It also adds extra detail about equinoxes and daylight length, but those
> additions are consistent with the reference … Overall, the meaning is preserved.

---

## Changes by lesson

| Lesson | What changed |
|---|---|
| **Root** | `README.md` setup rewritten for both deployment types, LLM integration step, "videos vs. this repo" table. `.env.example` documents both options. `requirements.txt` updated. |
| **5.2** `galileo_setup.py` | Detects the deployment type and stops if none or both are set; `start_session(name=)`; `terminate()` at the end. |
| **6.2** 01–02 | Renames and `start_session(name=)`; the missing `agent_utils.py` was rebuilt. |
| **6.2** 03 | Configures the shared context logger that `@log` writes to, instead of an unused separate logger. |
| **6.2** 04 | Renames; `splunk_ao_context.init(...)` in the setup cell; the file-search cell creates or reuses its own vector store. |
| **6.3** 01, 03 | Configure the shared context logger instead of a second, project-less logger. 03 reads `input_tokens`/`output_tokens`. |
| **6.3** 02, **7.4** 05 | `splunk_ao_context.init(...)` before `SplunkAOTracingProcessor()`. |
| **7.2** 01–04 | Renames only. |
| **7.3** 02 | Creates its project; uses the prompt it creates instead of a hard-coded prompt name from the original author's account; Completeness → Instruction Adherence. |
| **7.3** 03, `experiment_utils.py` | Creates its project; `get_experiment(project_name=)`; suffix-tolerant score lookup that waits for scores to settle; quality gate is now `instruction_adherence >= 90%`. |
| **7.4** 02 | Completeness is now measured properly: handlers retrieve a reference passage and log it with `@log(span_type="retriever")`. Prose explains that Completeness is a RAG evaluator. |
| **7.4** 03, 04 | Create their project. |
| **7.5** 01, 02 | Create their project. |
| **7.5** 04 | Creates its project; composite-metric experiment runs with `function=` because local metrics need it. |
| **7.6** 01 | Creates its project; reuses the dataset if it already exists, so the notebook can be re-run. |
| **7.6** 03 | Creates its project; renamed evaluator functions. |

---

## Problems in the original repo

These were broken before the migration. All but the console steps are now fixed:

- **Fixed: `6.2_Logging_an_Agent/agent_utils.py` was missing.** It was never committed
  upstream, so 6.2 lessons 01–03 failed on import. It has been rebuilt from how the notebooks
  use it: sample questions and documents, `generate_session_id`, `get_random_question` and three
  small example tools (`get_openai_tools_schema`, `execute_tool`). It is not the author's
  original file.
- **Fixed: 6.2/04 cell 12** (OpenAI Agents file search) used an OpenAI vector store ID from the
  original author's OpenAI account. The cell now creates a small vector store named
  `splunk-ao-course-us-constitution` in *your* OpenAI account on first run, with a short
  public-domain excerpt of the US Constitution, and reuses it afterwards. It uses a few KB of
  OpenAI file storage; delete it from the OpenAI dashboard when you finish the course.
- **Fixed: saved notebook outputs were out of date.** They came from the Galileo SDK and
  included IDs from the original author's account, so they have been cleared. See
  [Sample output](#sample-output) for what a run looks like now.

Still needing a step in the console, by design (that is what these lessons teach):

- **7.5/02** needs the "Response Word Count Lesson" evaluator registered in the console first,
  as the notebook explains.
- **7.6/01** needs the `is_helpful_3` LLM-as-a-judge evaluator created in the console first, as
  the notebook explains.

---

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `AmbiguousConfigurationError` | Both on-prem and Observability Cloud variables are set. Keep one block. |
| `401` / `403` on `/projects` | The token used for API calls (`SPLUNK_AO_O11Y_API_TOKEN`, or `SPLUNK_AO_O11Y_TOKEN` if alone) lacks **API** scope. |
| Sessions appear in the console but no traces | The ingest token (`SPLUNK_AO_O11Y_TOKEN`) lacks **ingest** scope. Upload failures only show as a log line: `Failed to export spans batch code: 401`. |
| Experiments finish but LLM evaluator scores never appear | No LLM integration configured. See [Connect an LLM provider](#connect-an-llm-provider-needed-for-section-7). |
| Completeness is always 0 | No retriever span in the trace. See lesson 7.4/02. |
| A cell hangs on `start_session` or another SDK call | Occasionally a request to Splunk AO does not return. Interrupt the kernel and run the cell again. |
| Scores differ from the video or the notebook's expected values | Expected. See [Why your results will differ](#why-your-results-will-differ-from-the-videos). |
| `wait_for_metrics` times out although scores show in the console | The summary key has a suffix (`average_completeness_gpt`), or that evaluator is only scored per row. |

To see export errors in your own scripts:

```python
import logging
logging.basicConfig(level=logging.INFO)
logging.getLogger("splunk_ao.exporter").setLevel(logging.INFO)
```

---

## How this was verified

Everything was run with `splunk-ao` 0.8.1 on Python 3.12 against a Splunk Observability Cloud
account with an OpenAI integration:

- A static check imported every `splunk_ao` symbol used in the 34 scripts and notebooks
  and matched every SDK call's keyword arguments against the installed SDK.
- **Run successfully end to end:** 5.2 setup; 6.2/01–04; 6.3/01, 02,
  03 (with small call counts); 7.2/01–04; 7.3/01–03; 7.4/02–05; 7.5/01 and 04; 7.6/02 and 03.
- Trace uploads were checked for export errors. Evaluator scores were read back through the
  SDK. For example, 7.4/02 Completeness scores 1.0 for GOOD and 0.0 for BAD; 7.3 Instruction
  Adherence scores 0.75–1.0.
- 7.5/02 and 7.6/01 run up to the cell that needs a console-created evaluator.

---

## References

- [Splunk Agent Observability documentation](https://agent-observability-docs.splunk.com/)
- [Quickstart: log your first trace](https://agent-observability-docs.splunk.com/getting-started/quickstart)
- [Find your organization keys](https://agent-observability-docs.splunk.com/references/faqs/find-keys)
- [Set up an LLM integration](https://agent-observability-docs.splunk.com/concepts/evaluators/overview#set-up-an-llm-or-decision-model-integration)
- [Evaluators overview](https://agent-observability-docs.splunk.com/concepts/evaluators/overview)
- [Completeness (RAG evaluator)](https://agent-observability-docs.splunk.com/concepts/evaluators/rag/generation-quality/completeness)
- [Out-of-the-box evaluator categories](https://agent-observability-docs.splunk.com/concepts/evaluators/ootb-evaluator-categories)
- [How LLM-as-a-judge evaluators are calculated](https://agent-observability-docs.splunk.com/concepts/evaluators/how-llm-as-judge-evaluators-are-calculated)
- [Custom LLM evaluators in the console](https://agent-observability-docs.splunk.com/concepts/evaluators/custom-evaluators/custom-evaluators-ui-llm) and [code evaluators](https://agent-observability-docs.splunk.com/concepts/evaluators/custom-evaluators/custom-evaluators-ui-code)
- [Local evaluators](https://agent-observability-docs.splunk.com/how-to-guides/evaluators/create-local-evaluator/create-local-evaluator)
- [Autotune (formerly CLHF)](https://agent-observability-docs.splunk.com/concepts/evaluators/autotune-llm-as-a-judge-evaluators)
- [Luna evaluation models](https://agent-observability-docs.splunk.com/concepts/luna/luna)
- [Splunk AO Python SDK](https://github.com/splunk/splunk-ao-python) and its [CHANGELOG](https://github.com/splunk/splunk-ao-python/blob/main/CHANGELOG.md)
- [Official `galileo` → `splunk-ao` migration guide](https://github.com/splunk/splunk-ao-python/blob/main/splunk-ao-migration-tool/README.md)
