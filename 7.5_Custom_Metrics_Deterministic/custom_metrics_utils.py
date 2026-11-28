"""
Custom Metrics Utilities for Module 7.6 - Deterministic Metrics

This module provides:
1. Sample data for testing custom metrics
2. Helper functions for metric creation
3. Pre-built metric examples
4. Validation utilities
"""

import re
import json
import random
import string
from datetime import datetime
from typing import Any, Optional, List, Dict, Callable, Union
from dataclasses import dataclass

try:
    import jsonschema
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

try:
    from pydantic import BaseModel, ValidationError
    HAS_PYDANTIC = True
except ImportError:
    HAS_PYDANTIC = False


# =============================================================================
# Experiment Naming Utilities
# =============================================================================

def generate_experiment_id() -> str:
    """Generate a short unique ID for experiment naming."""
    timestamp = datetime.now().strftime("%m%d_%H%M")
    suffix = ''.join(random.choices(string.ascii_lowercase, k=4))
    return f"{timestamp}_{suffix}"


# =============================================================================
# Sample Data for Testing Metrics
# =============================================================================

SAMPLE_RESPONSES_GOOD = [
    {
        "input": "What are the benefits of exercise?",
        "output": """Here are the key benefits of exercise:

1. **Improved cardiovascular health** - Regular exercise strengthens your heart and improves circulation.
2. **Better mental health** - Exercise releases endorphins that boost mood and reduce anxiety.
3. **Weight management** - Physical activity helps burn calories and maintain healthy weight.

Would you like more details on any of these benefits?""",
        "expected_format": "bullet_points",
        "expected_sections": ["benefits", "follow-up"],
        "metadata": {"category": "health", "difficulty": "easy"}
    },
    {
        "input": "Summarize the key points about climate change",
        "output": """**Summary: Climate Change Key Points**

Climate change refers to long-term shifts in global temperatures and weather patterns. Key points:

- **Cause**: Primarily driven by human activities, especially burning fossil fuels
- **Effects**: Rising sea levels, extreme weather events, biodiversity loss
- **Solutions**: Renewable energy, carbon reduction, policy changes

*Source: IPCC Reports*""",
        "expected_format": "structured",
        "expected_sections": ["summary", "cause", "effects", "solutions"],
        "metadata": {"category": "environment", "difficulty": "medium"}
    },
    {
        "input": "Explain API response format",
        "output": """{
    "status": "success",
    "data": {
        "explanation": "An API response typically includes a status code, headers, and a body containing the requested data or error information.",
        "format": "JSON",
        "components": ["status", "headers", "body"]
    }
}""",
        "expected_format": "json",
        "metadata": {"category": "technical", "difficulty": "medium"}
    }
]

SAMPLE_RESPONSES_BAD = [
    {
        "input": "List three tips for productivity",
        "output": "just work harder lol",  # Too short, no structure
        "expected_format": "bullet_points",
        "issues": ["too_short", "no_structure", "unprofessional"]
    },
    {
        "input": "Provide a JSON response with user data",
        "output": "{name: John, age: 30}",  # Invalid JSON (unquoted keys)
        "expected_format": "json",
        "issues": ["invalid_json"]
    },
    {
        "input": "Explain the concept in exactly 3 sentences",
        "output": "Machine learning is AI. It learns from data. Neural networks are deep. They have layers. Training takes time. GPUs help.",  # 6 sentences, not 3
        "expected_format": "sentence_count",
        "expected_count": 3,
        "issues": ["wrong_sentence_count"]
    },
    {
        "input": "Respond professionally to the customer",
        "output": "whatever dude, just restart ur computer smh",  # Unprofessional
        "expected_format": "professional",
        "issues": ["unprofessional", "informal", "no_greeting"]
    }
]

SAMPLE_JSON_RESPONSES = [
    # Valid JSON responses
    {
        "input": "Get user profile",
        "output": '{"name": "John Doe", "email": "john@example.com", "age": 30}',
        "is_valid": True,
        "schema": {"required": ["name", "email"]}
    },
    {
        "input": "List products",
        "output": '{"products": [{"id": 1, "name": "Widget"}, {"id": 2, "name": "Gadget"}], "total": 2}',
        "is_valid": True,
        "schema": {"required": ["products", "total"]}
    },
    # Invalid JSON responses
    {
        "input": "Get settings",
        "output": '{settings: {theme: dark}}',  # Unquoted keys
        "is_valid": False,
        "error_type": "parse_error"
    },
    {
        "input": "Get config",
        "output": '{"name": "Config", "value": }',  # Missing value
        "is_valid": False,
        "error_type": "parse_error"
    },
    {
        "input": "Get user",
        "output": '{"name": "Jane", "status": "active"}',  # Missing required field
        "is_valid": True,
        "schema": {"required": ["name", "email"]},  # email is missing
        "schema_valid": False
    }
]


def get_sample_responses(include_bad: bool = True) -> List[Dict]:
    """Get sample responses for testing metrics."""
    responses = SAMPLE_RESPONSES_GOOD.copy()
    if include_bad:
        responses.extend(SAMPLE_RESPONSES_BAD)
    return responses


def get_sample_json_responses() -> List[Dict]:
    """Get sample JSON responses for testing JSON validation metrics."""
    return SAMPLE_JSON_RESPONSES.copy()


# =============================================================================
# Pre-Built Metric Functions
# =============================================================================

def word_count_scorer(*, output: str, **kwargs) -> int:
    """
    Count the number of words in the output.
    
    This is the scorer function for a word count metric.
    """
    if not output:
        return 0
    return len(output.split())


def word_count_aggregator(*, scores: List[int], **kwargs) -> float:
    """
    Calculate the average word count across all outputs.
    
    This is the aggregator function for a word count metric.
    """
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def character_count_scorer(*, output: str, **kwargs) -> int:
    """Count characters (excluding whitespace)."""
    if not output:
        return 0
    return len(output.replace(" ", "").replace("\n", ""))


def sentence_count_scorer(*, output: str, **kwargs) -> int:
    """Count sentences in the output."""
    if not output:
        return 0
    # Simple sentence detection
    sentences = re.split(r'[.!?]+', output)
    return len([s for s in sentences if s.strip()])


def contains_keyword_scorer(*, output: str, keywords: List[str], **kwargs) -> float:
    """
    Check if output contains required keywords.
    Returns the percentage of keywords found (0.0 to 1.0).
    """
    if not output or not keywords:
        return 0.0
    
    output_lower = output.lower()
    found = sum(1 for kw in keywords if kw.lower() in output_lower)
    return found / len(keywords)


def forbidden_words_scorer(*, output: str, forbidden: List[str], **kwargs) -> float:
    """
    Check for forbidden words/phrases.
    Returns 1.0 if no forbidden words found, 0.0 if any found.
    """
    if not output:
        return 1.0
    
    output_lower = output.lower()
    for word in forbidden:
        if word.lower() in output_lower:
            return 0.0
    return 1.0


def is_valid_json_scorer(*, output: str, **kwargs) -> float:
    """
    Check if output is valid JSON.
    Returns 1.0 for valid JSON, 0.0 for invalid.
    """
    if not output:
        return 0.0
    try:
        json.loads(output)
        return 1.0
    except json.JSONDecodeError:
        return 0.0


def json_has_required_fields_scorer(*, output: str, required_fields: List[str], **kwargs) -> float:
    """
    Check if JSON output has all required fields.
    Returns the percentage of required fields present.
    """
    if not output or not required_fields:
        return 0.0
    
    try:
        data = json.loads(output)
        if not isinstance(data, dict):
            return 0.0
        found = sum(1 for field in required_fields if field in data)
        return found / len(required_fields)
    except json.JSONDecodeError:
        return 0.0


def starts_with_greeting_scorer(*, output: str, **kwargs) -> float:
    """
    Check if response starts with a greeting.
    Returns 1.0 if starts with greeting, 0.0 otherwise.
    """
    if not output:
        return 0.0
    
    greetings = ["hi", "hello", "hey", "greetings", "good morning", 
                 "good afternoon", "good evening", "dear", "thank you for"]
    output_lower = output.lower().strip()
    
    for greeting in greetings:
        if output_lower.startswith(greeting):
            return 1.0
    return 0.0


def has_call_to_action_scorer(*, output: str, **kwargs) -> float:
    """
    Check if response ends with a call to action or offer to help.
    """
    if not output:
        return 0.0
    
    cta_patterns = [
        r"let me know",
        r"feel free to",
        r"don't hesitate",
        r"I'm here to help",
        r"is there anything else",
        r"would you like",
        r"can I help",
        r"please reach out",
        r"\?$"  # Ends with a question
    ]
    
    output_lower = output.lower()
    for pattern in cta_patterns:
        if re.search(pattern, output_lower):
            return 1.0
    return 0.0


def length_in_range_scorer(
    *, 
    output: str, 
    min_words: int = 0, 
    max_words: int = float('inf'),
    **kwargs
) -> float:
    """
    Check if output word count is within range.
    Returns 1.0 if in range, 0.0 otherwise.
    """
    if not output:
        return 0.0 if min_words > 0 else 1.0
    
    word_count = len(output.split())
    if min_words <= word_count <= max_words:
        return 1.0
    return 0.0


def has_bullet_points_scorer(*, output: str, min_bullets: int = 1, **kwargs) -> float:
    """
    Check if output contains bullet points.
    """
    if not output:
        return 0.0
    
    bullet_patterns = [
        r'^[-•*]\s',  # Dash, bullet, or asterisk at line start
        r'^\d+\.\s',  # Numbered list
        r'^[a-z]\)\s',  # Letter list
    ]
    
    lines = output.split('\n')
    bullet_count = 0
    
    for line in lines:
        line = line.strip()
        for pattern in bullet_patterns:
            if re.match(pattern, line, re.MULTILINE):
                bullet_count += 1
                break
    
    if bullet_count >= min_bullets:
        return 1.0
    return bullet_count / min_bullets if min_bullets > 0 else 0.0


# =============================================================================
# Schema Validation Helpers
# =============================================================================

def validate_json_schema(data: dict, schema: dict) -> tuple[bool, Optional[str]]:
    """
    Validate a dict against a JSON schema.
    
    Returns:
        (is_valid, error_message or None)
    """
    if not HAS_JSONSCHEMA:
        raise ImportError("jsonschema package required. Install with: pip install jsonschema")
    
    try:
        jsonschema.validate(instance=data, schema=schema)
        return True, None
    except jsonschema.ValidationError as e:
        return False, str(e.message)


def json_schema_scorer(*, output: str, schema: dict, **kwargs) -> float:
    """
    Validate output against a JSON schema.
    Returns 1.0 if valid, 0.0 if invalid.
    """
    try:
        data = json.loads(output)
        is_valid, _ = validate_json_schema(data, schema)
        return 1.0 if is_valid else 0.0
    except (json.JSONDecodeError, ImportError):
        return 0.0


# =============================================================================
# Response Quality Composite Helpers
# =============================================================================

@dataclass
class MetricResult:
    """Result from a metric evaluation."""
    name: str
    score: float
    passed: bool
    threshold: float
    details: Optional[str] = None


def evaluate_response_quality(
    output: str,
    min_words: int = 20,
    max_words: int = 500,
    require_greeting: bool = False,
    require_cta: bool = False,
    required_keywords: Optional[List[str]] = None,
    forbidden_words: Optional[List[str]] = None
) -> Dict[str, MetricResult]:
    """
    Run multiple quality checks on a response.
    
    Returns dict of metric_name -> MetricResult
    """
    results = {}
    
    # Word count check
    word_count = len(output.split()) if output else 0
    in_range = min_words <= word_count <= max_words
    results['word_count'] = MetricResult(
        name='word_count',
        score=word_count,
        passed=in_range,
        threshold=min_words,
        details=f"{word_count} words (range: {min_words}-{max_words})"
    )
    
    # Greeting check
    if require_greeting:
        greeting_score = starts_with_greeting_scorer(output=output)
        results['has_greeting'] = MetricResult(
            name='has_greeting',
            score=greeting_score,
            passed=greeting_score >= 0.5,
            threshold=0.5
        )
    
    # CTA check
    if require_cta:
        cta_score = has_call_to_action_scorer(output=output)
        results['has_cta'] = MetricResult(
            name='has_cta',
            score=cta_score,
            passed=cta_score >= 0.5,
            threshold=0.5
        )
    
    # Keywords check
    if required_keywords:
        kw_score = contains_keyword_scorer(output=output, keywords=required_keywords)
        results['required_keywords'] = MetricResult(
            name='required_keywords',
            score=kw_score,
            passed=kw_score >= 1.0,
            threshold=1.0,
            details=f"Found {int(kw_score * len(required_keywords))}/{len(required_keywords)} keywords"
        )
    
    # Forbidden words check
    if forbidden_words:
        forbidden_score = forbidden_words_scorer(output=output, forbidden=forbidden_words)
        results['no_forbidden_words'] = MetricResult(
            name='no_forbidden_words',
            score=forbidden_score,
            passed=forbidden_score >= 1.0,
            threshold=1.0
        )
    
    return results


def calculate_composite_score(results: Dict[str, MetricResult], weights: Optional[Dict[str, float]] = None) -> float:
    """
    Calculate a weighted composite score from multiple metric results.
    
    Args:
        results: Dict of metric results
        weights: Optional dict of metric_name -> weight (defaults to equal weights)
    
    Returns:
        Weighted average score (0.0 to 1.0)
    """
    if not results:
        return 0.0
    
    if weights is None:
        weights = {name: 1.0 for name in results.keys()}
    
    total_weight = 0.0
    weighted_sum = 0.0
    
    for name, result in results.items():
        weight = weights.get(name, 1.0)
        # Normalize score to 0-1 range if needed
        normalized_score = min(1.0, result.score) if result.score <= 1.0 else result.passed * 1.0
        weighted_sum += normalized_score * weight
        total_weight += weight
    
    return weighted_sum / total_weight if total_weight > 0 else 0.0


# =============================================================================
# Display Helpers
# =============================================================================

def print_metric_results(results: Dict[str, MetricResult], title: str = "Metric Results") -> None:
    """Pretty print metric results."""
    print(f"\n{'=' * 60}")
    print(f"📊 {title}")
    print('=' * 60)
    
    for name, result in results.items():
        status = "✅ PASS" if result.passed else "❌ FAIL"
        score_str = f"{result.score:.2f}" if isinstance(result.score, float) else str(result.score)
        print(f"\n{name}:")
        print(f"  Score: {score_str} | Threshold: {result.threshold} | {status}")
        if result.details:
            print(f"  Details: {result.details}")
    
    print('=' * 60)


def demo_metric(
    metric_func: Callable,
    output: str,
    metric_name: str,
    **kwargs
) -> float:
    """
    Demo a metric function with pretty output.
    """
    score = metric_func(output=output, **kwargs)
    
    print(f"\n📏 {metric_name}")
    print(f"   Output: {output[:100]}..." if len(output) > 100 else f"   Output: {output}")
    print(f"   Score: {score}")
    
    return score


# =============================================================================
# LocalMetricConfig Helper
# =============================================================================

def create_local_metric_config(
    name: str,
    scorer_fn: Callable,
    aggregator_fn: Optional[Callable] = None,
    scorer_kwargs: Optional[Dict] = None
) -> Dict:
    """
    Create a configuration dict for a local metric.
    
    This helps construct the LocalMetricConfig format expected by Splunk AO.
    
    Example:
        config = create_local_metric_config(
            name="word_count",
            scorer_fn=word_count_scorer,
            aggregator_fn=word_count_aggregator
        )
    """
    config = {
        "name": name,
        "scorer_fn": scorer_fn,
    }
    
    if aggregator_fn:
        config["aggregator_fn"] = aggregator_fn
    
    if scorer_kwargs:
        config["scorer_kwargs"] = scorer_kwargs
    
    return config


# =============================================================================
# Sample Test Cases for Experiments
# =============================================================================

CUSTOMER_SUPPORT_RESPONSES = [
    {
        "input": "My order hasn't arrived yet",
        "output": "Hi there! I'm sorry to hear your order hasn't arrived. Let me look into that for you right away. Can you please provide your order number so I can track it? I'm here to help get this resolved!",
        "expected_quality": "high"
    },
    {
        "input": "I want a refund",
        "output": "I understand you'd like a refund. I'll be happy to help with that. To process your refund, I'll need your order number. Refunds typically take 3-5 business days to appear on your statement. Is there anything else I can help with?",
        "expected_quality": "high"
    },
    {
        "input": "This product is broken",
        "output": "Sorry bout that. Return it I guess.",
        "expected_quality": "low"
    },
    {
        "input": "How do I cancel?",
        "output": "whatever",
        "expected_quality": "low"
    },
    {
        "input": "Can you help me?",
        "output": "Hello! Of course, I'd be happy to help you today. What can I assist you with? Whether it's an order question, product inquiry, or anything else - I'm here for you!",
        "expected_quality": "high"
    }
]


def get_customer_support_test_data() -> List[Dict]:
    """Get customer support test data for metric experiments."""
    return CUSTOMER_SUPPORT_RESPONSES.copy()


def get_mixed_quality_data() -> List[Dict]:
    """Get a mix of good and bad responses for testing metrics."""
    return get_sample_responses(include_bad=True)
