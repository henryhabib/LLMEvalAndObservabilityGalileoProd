"""
Agent utilities for Module 6.2 - Logging an Agent

Shared sample data and helpers imported by the 6.2 notebooks:
- SAMPLE_QUESTIONS / get_random_question(): questions to send to the model
- SAMPLE_DOCUMENTS: short documents used for retriever-span examples
- generate_session_id(): unique session names
- get_openai_tools_schema() / execute_tool(): a small set of example tools

Note: the original agent_utils.py was never committed to this repository.
This version was rebuilt from how the notebooks use it during the move to
Splunk Agent Observability. See MIGRATION.md.
"""

import json
import random
import uuid
from datetime import datetime
from typing import Any


# =============================================================================
# Sample data
# =============================================================================

SAMPLE_QUESTIONS = [
    "What is the capital of France?",
    "Explain quantum computing in simple terms.",
    "How do neural networks learn?",
    "What are the benefits of renewable energy?",
    "Summarize the history of the internet.",
    "What is the difference between AI and machine learning?",
    "How does blockchain technology work?",
    "Explain the concept of climate change.",
    "What are the main principles of object-oriented programming?",
    "How do vaccines work?",
]

# Plain strings so notebooks can slice them, e.g. SAMPLE_DOCUMENTS[0][:200].
SAMPLE_DOCUMENTS = [
    # [0] ai_overview.pdf
    "Artificial intelligence (AI) is the field of building computer systems that perform tasks "
    "that normally require human intelligence, such as understanding language, recognising images "
    "and making decisions. Machine learning, a subset of AI, lets computers learn patterns from data "
    "instead of following explicitly programmed rules. Deep learning uses neural networks with many "
    "layers and powers most modern language and vision models.",
    # [1] ml_basics.pdf
    "Machine learning models are trained on examples. In supervised learning the training data has "
    "labels, and the model learns to predict them. In unsupervised learning the model finds structure "
    "in unlabelled data, such as clusters. Models are evaluated on held-out data to check that they "
    "generalise rather than memorise the training set.",
    # [2] computing_history.pdf
    "The history of computing runs from mechanical calculators to modern cloud systems. Charles "
    "Babbage designed the Analytical Engine in the 1830s, and Ada Lovelace wrote what is often called "
    "the first program for it. Electronic computers such as ENIAC appeared in the 1940s, the "
    "transistor and integrated circuit made computers smaller and cheaper, and personal computers and "
    "the internet brought computing to homes in the 1980s and 1990s.",
    # [3] renewable_energy.pdf
    "Renewable energy comes from sources that replenish naturally, such as sunlight, wind, water and "
    "geothermal heat. Solar panels and wind turbines produce electricity without burning fuel, which "
    "cuts greenhouse gas emissions and air pollution. Their main challenge is variability, which is "
    "addressed with storage such as batteries and with wider electricity grids.",
]


# =============================================================================
# Helpers
# =============================================================================

def generate_session_id() -> str:
    """Generate a unique, readable session name."""
    return f"session-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


def get_random_question() -> str:
    """Pick a random question from SAMPLE_QUESTIONS."""
    return random.choice(SAMPLE_QUESTIONS)


# =============================================================================
# Example tools
# =============================================================================

_WEATHER = {
    "paris": "18°C, partly cloudy",
    "london": "14°C, light rain",
    "new york": "21°C, sunny",
    "tokyo": "24°C, humid",
}


def _get_weather(city: str) -> str:
    return f"The weather in {city.title()} is {_WEATHER.get(city.lower(), '20°C, clear')}."


def _calculate(expression: str) -> str:
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "Error: only numbers and + - * / ( ) are allowed."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))  # restricted to arithmetic above
    except Exception as exc:  # e.g. division by zero
        return f"Error: {exc}"


def _search_documents(query: str) -> str:
    words = {w for w in query.lower().split() if len(w) > 3}
    ranked = sorted(SAMPLE_DOCUMENTS, key=lambda d: -sum(w in d.lower() for w in words))
    return ranked[0][:300]


_TOOLS = {
    "get_weather": (_get_weather, "Get the current weather for a city.",
                    {"city": {"type": "string", "description": "City name, e.g. Paris"}}),
    "calculate": (_calculate, "Evaluate a basic arithmetic expression.",
                  {"expression": {"type": "string", "description": "e.g. (12 + 3) * 4"}}),
    "search_documents": (_search_documents, "Search the sample knowledge base.",
                         {"query": {"type": "string", "description": "What to look for"}}),
}


def get_openai_tools_schema() -> list[dict[str, Any]]:
    """Return the example tools in OpenAI Chat Completions `tools=` format."""
    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": {"type": "object", "properties": params, "required": list(params)},
            },
        }
        for name, (_, description, params) in _TOOLS.items()
    ]


def execute_tool(tool_name: str, arguments: dict | str) -> str:
    """Run one of the example tools. `arguments` may be a dict or a JSON string."""
    if isinstance(arguments, str):
        arguments = json.loads(arguments or "{}")
    if tool_name not in _TOOLS:
        return f"Error: unknown tool '{tool_name}'"
    fn = _TOOLS[tool_name][0]
    return fn(**arguments)
