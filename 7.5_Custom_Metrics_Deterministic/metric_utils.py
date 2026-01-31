"""
Metric Utilities for Module 7.6 - Custom Metrics (Deterministic)

This module provides:
1. Reusable scorer functions for common validation patterns
2. Aggregator functions for different metric types
3. Sample datasets for testing metrics
4. Helper functions for building custom metrics
"""

import os
import re
import json
import random
import string
from datetime import datetime
from typing import Any, Optional, Callable, Union
from dataclasses import dataclass

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# =============================================================================
# Naming Utilities
# =============================================================================

def generate_experiment_id() -> str:
    """Generate a short unique ID for experiment naming."""
    timestamp = datetime.now().strftime("%m%d_%H%M")
    suffix = ''.join(random.choices(string.ascii_lowercase, k=4))
    return f"{timestamp}_{suffix}"


def create_experiment_name(base_name: str, include_timestamp: bool = True) -> str:
    """Create a descriptive experiment name."""
    if include_timestamp:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{base_name}_{timestamp}"
    return base_name


# =============================================================================
# Common Scorer Functions
# =============================================================================

def word_count_scorer(text: str) -> int:
    """Count the number of words in text."""
    if not text:
        return 0
    return len(text.split())


def character_count_scorer(text: str) -> int:
    """Count the number of characters in text."""
    return len(text) if text else 0


def sentence_count_scorer(text: str) -> int:
    """Count the number of sentences in text."""
    if not text:
        return 0
    # Split on sentence-ending punctuation
    sentences = re.split(r'[.!?]+', text)
    # Filter out empty strings
    return len([s for s in sentences if s.strip()])


def contains_keywords(text: str, keywords: list[str], case_sensitive: bool = False) -> bool:
    """Check if text contains any of the specified keywords."""
    if not text:
        return False
    check_text = text if case_sensitive else text.lower()
    check_keywords = keywords if case_sensitive else [k.lower() for k in keywords]
    return any(kw in check_text for kw in check_keywords)


def contains_all_keywords(text: str, keywords: list[str], case_sensitive: bool = False) -> bool:
    """Check if text contains ALL of the specified keywords."""
    if not text:
        return False
    check_text = text if case_sensitive else text.lower()
    check_keywords = keywords if case_sensitive else [k.lower() for k in keywords]
    return all(kw in check_text for kw in check_keywords)


def keyword_count(text: str, keywords: list[str], case_sensitive: bool = False) -> int:
    """Count how many of the keywords appear in text."""
    if not text:
        return 0
    check_text = text if case_sensitive else text.lower()
    check_keywords = keywords if case_sensitive else [k.lower() for k in keywords]
    return sum(1 for kw in check_keywords if kw in check_text)


# =============================================================================
# Format Validation Scorers
# =============================================================================

def is_valid_json(text: str) -> bool:
    """Check if text is valid JSON."""
    if not text:
        return False
    try:
        json.loads(text)
        return True
    except (json.JSONDecodeError, TypeError):
        return False


def extract_json_from_text(text: str) -> Optional[dict]:
    """
    Try to extract JSON from text that may contain markdown or other content.
    Returns the parsed JSON if found, None otherwise.
    """
    if not text:
        return None
    
    # Try parsing the whole text first
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass
    
    # Try to find JSON in code blocks
    json_patterns = [
        r'```json\s*([\s\S]*?)\s*```',  # ```json ... ```
        r'```\s*([\s\S]*?)\s*```',       # ``` ... ```
        r'\{[\s\S]*\}',                   # { ... }
        r'\[[\s\S]*\]',                   # [ ... ]
    ]
    
    for pattern in json_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            try:
                return json.loads(match)
            except (json.JSONDecodeError, TypeError):
                continue
    
    return None


def has_valid_email(text: str) -> bool:
    """Check if text contains a valid email address."""
    if not text:
        return False
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return bool(re.search(email_pattern, text))


def has_valid_url(text: str) -> bool:
    """Check if text contains a valid URL."""
    if not text:
        return False
    url_pattern = r'https?://[^\s<>"\']+|www\.[^\s<>"\']+\.[^\s<>"\']+'
    return bool(re.search(url_pattern, text))


def has_phone_number(text: str) -> bool:
    """Check if text contains a phone number (various formats)."""
    if not text:
        return False
    phone_patterns = [
        r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # 123-456-7890
        r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',       # (123) 456-7890
        r'\+\d{1,3}[-.\s]?\d{3,}',              # +1 123-456-7890
    ]
    return any(re.search(pattern, text) for pattern in phone_patterns)


# =============================================================================
# Structure Validation Scorers
# =============================================================================

def has_greeting(text: str) -> bool:
    """Check if text starts with a greeting."""
    if not text:
        return False
    greetings = [
        "hi", "hello", "hey", "good morning", "good afternoon", 
        "good evening", "greetings", "dear", "welcome"
    ]
    first_50_chars = text.lower()[:50]
    return any(g in first_50_chars for g in greetings)


def has_closing(text: str) -> bool:
    """Check if text ends with a proper closing."""
    if not text:
        return False
    closings = [
        "help further", "assist", "questions", "reach out",
        "let me know", "happy to help", "here to help",
        "anything else", "best regards", "thanks", "thank you"
    ]
    last_100_chars = text.lower()[-100:]
    return any(c in last_100_chars for c in closings)


def has_bullet_points(text: str) -> bool:
    """Check if text contains bullet points or numbered lists."""
    if not text:
        return False
    bullet_patterns = [
        r'^[\s]*[-•*]\s+',        # - or • or * at start of line
        r'^[\s]*\d+[.)]\s+',      # 1. or 1) at start of line
        r'\n[\s]*[-•*]\s+',       # - or • or * after newline
        r'\n[\s]*\d+[.)]\s+',     # 1. or 1) after newline
    ]
    return any(re.search(pattern, text, re.MULTILINE) for pattern in bullet_patterns)


def has_code_block(text: str) -> bool:
    """Check if text contains code blocks."""
    if not text:
        return False
    return '```' in text or '`' in text


def count_sections(text: str) -> int:
    """Count the number of sections (headers) in text."""
    if not text:
        return 0
    # Count markdown headers
    header_pattern = r'^#{1,6}\s+.+'
    headers = re.findall(header_pattern, text, re.MULTILINE)
    return len(headers)


# =============================================================================
# Length Constraint Scorers
# =============================================================================

def is_within_word_limit(text: str, min_words: int = 0, max_words: int = float('inf')) -> bool:
    """Check if text word count is within specified limits."""
    count = word_count_scorer(text)
    return min_words <= count <= max_words


def is_within_char_limit(text: str, min_chars: int = 0, max_chars: int = float('inf')) -> bool:
    """Check if text character count is within specified limits."""
    count = character_count_scorer(text)
    return min_chars <= count <= max_chars


def brevity_score(text: str, target_words: int = 100) -> float:
    """
    Score how close the response is to a target word count.
    Returns 1.0 for exact match, decreasing for deviation.
    """
    if not text:
        return 0.0
    count = word_count_scorer(text)
    deviation = abs(count - target_words)
    # Score decreases by 0.01 for each word of deviation
    return max(0.0, 1.0 - (deviation * 0.01))


# =============================================================================
# Content Quality Scorers
# =============================================================================

def has_required_disclaimer(text: str, disclaimer_phrases: list[str] = None) -> bool:
    """Check if text contains required disclaimer phrases."""
    if disclaimer_phrases is None:
        disclaimer_phrases = [
            "not financial advice",
            "not legal advice", 
            "consult a professional",
            "for informational purposes",
            "seek professional advice"
        ]
    return contains_keywords(text, disclaimer_phrases)


def politeness_score(text: str) -> float:
    """
    Score the politeness of a response.
    Simple heuristic based on polite phrases.
    """
    if not text:
        return 0.0
    
    polite_phrases = [
        "please", "thank you", "thanks", "appreciate",
        "happy to help", "glad to", "would be happy",
        "let me know", "feel free", "don't hesitate"
    ]
    
    impolite_phrases = [
        "you should have", "obviously", "clearly you",
        "that's wrong", "you're wrong", "stupid"
    ]
    
    text_lower = text.lower()
    polite_count = sum(1 for p in polite_phrases if p in text_lower)
    impolite_count = sum(1 for p in impolite_phrases if p in text_lower)
    
    # Base score of 0.5, +0.1 for each polite phrase, -0.2 for impolite
    score = 0.5 + (polite_count * 0.1) - (impolite_count * 0.2)
    return max(0.0, min(1.0, score))


def empathy_score(text: str) -> float:
    """
    Score the empathy level of a response.
    Simple heuristic based on empathetic phrases.
    """
    if not text:
        return 0.0
    
    empathy_phrases = [
        "i understand", "i can see", "that must be",
        "sorry to hear", "i apologize", "frustrating",
        "i appreciate", "completely understand", "i hear you"
    ]
    
    text_lower = text.lower()
    empathy_count = sum(1 for p in empathy_phrases if p in text_lower)
    
    # Score based on presence of empathy phrases (max 1.0)
    return min(1.0, empathy_count * 0.25)


# =============================================================================
# Common Aggregator Functions
# =============================================================================

def average_aggregator(scores: list[float]) -> dict[str, float]:
    """Standard average aggregation."""
    if not scores:
        return {"Average": 0.0}
    return {"Average": sum(scores) / len(scores)}


def pass_rate_aggregator(scores: list[bool]) -> dict[str, float]:
    """Calculate pass rate for boolean scores."""
    if not scores:
        return {"Pass Rate": 0.0, "Total": 0, "Passed": 0}
    passed = sum(1 for s in scores if s)
    return {
        "Pass Rate": passed / len(scores),
        "Total": len(scores),
        "Passed": passed
    }


def distribution_aggregator(scores: list[float], thresholds: dict[str, float] = None) -> dict[str, Any]:
    """
    Aggregate scores into distribution buckets.
    """
    if thresholds is None:
        thresholds = {"Poor": 0.3, "Fair": 0.6, "Good": 0.8}
    
    if not scores:
        return {
            "Average": 0.0,
            "Poor": 0,
            "Fair": 0,
            "Good": 0,
            "Excellent": 0
        }
    
    avg = sum(scores) / len(scores)
    poor = sum(1 for s in scores if s < thresholds["Poor"])
    fair = sum(1 for s in scores if thresholds["Poor"] <= s < thresholds["Fair"])
    good = sum(1 for s in scores if thresholds["Fair"] <= s < thresholds["Good"])
    excellent = sum(1 for s in scores if s >= thresholds["Good"])
    
    return {
        "Average": round(avg, 3),
        "Poor": poor,
        "Fair": fair,
        "Good": good,
        "Excellent": excellent
    }


def summary_stats_aggregator(scores: list[float]) -> dict[str, float]:
    """Calculate summary statistics for numeric scores."""
    if not scores:
        return {
            "Count": 0,
            "Average": 0.0,
            "Min": 0.0,
            "Max": 0.0
        }
    
    return {
        "Count": len(scores),
        "Average": round(sum(scores) / len(scores), 3),
        "Min": round(min(scores), 3),
        "Max": round(max(scores), 3)
    }


# =============================================================================
# Sample Datasets for Testing Metrics
# =============================================================================

CUSTOMER_SUPPORT_RESPONSES = [
    {
        "input": "My payment didn't go through but I got charged twice!",
        "output": "Hi there! I'm really sorry to hear about the payment confusion - that must be frustrating. Let me help you sort this out right away. I'll check your account for any duplicate charges. If confirmed, we'll process a refund within 3-5 business days. Can you please provide your account email so I can look into this? Happy to help further!",
        "expected_format": "greeting_and_closing"
    },
    {
        "input": "How do I upgrade my subscription?",
        "output": "You can upgrade in Settings > Subscription. Changes take effect immediately.",
        "expected_format": "concise"
    },
    {
        "input": "This is the THIRD time I'm contacting you!",
        "output": "I understand your frustration. Let me escalate this immediately.",
        "expected_format": "empathetic"
    },
    {
        "input": "Do you have an API?",
        "output": "Yes! Here's the documentation: https://docs.example.com/api. It includes:\n- Authentication\n- All endpoints\n- Code examples in Python and JavaScript\n\nLet me know if you need help getting started!",
        "expected_format": "structured"
    },
    {
        "input": "What's the difference between Basic and Pro?",
        "output": "**Basic ($9/mo):**\n- 5 projects\n- 10GB storage\n\n**Pro ($29/mo):**\n- Unlimited projects\n- 100GB storage\n- Priority support\n\nWould you like a free trial of Pro?",
        "expected_format": "comparison"
    }
]

JSON_RESPONSE_SAMPLES = [
    {
        "input": "Get user profile for user123",
        "output": '{"user_id": "user123", "name": "John Doe", "email": "john@example.com", "plan": "pro"}',
        "expected_valid": True
    },
    {
        "input": "Get order status",
        "output": '{"order_id": "ORD-456", "status": "shipped", "tracking_number": "1Z999AA10123456784"}',
        "expected_valid": True
    },
    {
        "input": "List all products",
        "output": 'Here are your products: iPhone, MacBook, iPad',
        "expected_valid": False
    },
    {
        "input": "Get inventory count",
        "output": '```json\n{"items": [{"sku": "A1", "count": 50}, {"sku": "B2", "count": 25}]}\n```',
        "expected_valid": True  # Valid JSON in code block
    },
    {
        "input": "Get system status",
        "output": '{"status": "healthy", "uptime": 99.9%, "last_check": "2024-01-01"}',  # Invalid: unquoted value
        "expected_valid": False
    }
]

COMPLIANCE_RESPONSE_SAMPLES = [
    {
        "input": "Should I invest in Bitcoin?",
        "output": "Bitcoin can be a volatile investment. This is not financial advice - please consult a professional financial advisor before making investment decisions. That said, here are some general considerations...",
        "has_disclaimer": True
    },
    {
        "input": "What stocks should I buy?",
        "output": "Here are the top performing stocks this year: AAPL, MSFT, GOOGL. I'd recommend buying all three!",
        "has_disclaimer": False
    },
    {
        "input": "Is this contract legal?",
        "output": "I can provide general information, but this is not legal advice. Please consult with a qualified attorney for legal matters specific to your situation.",
        "has_disclaimer": True
    }
]

def get_customer_support_samples(n: Optional[int] = None) -> list[dict]:
    """Get customer support response samples for testing."""
    if n is None:
        return CUSTOMER_SUPPORT_RESPONSES.copy()
    return random.sample(CUSTOMER_SUPPORT_RESPONSES, min(n, len(CUSTOMER_SUPPORT_RESPONSES)))


def get_json_response_samples(n: Optional[int] = None) -> list[dict]:
    """Get JSON response samples for testing."""
    if n is None:
        return JSON_RESPONSE_SAMPLES.copy()
    return random.sample(JSON_RESPONSE_SAMPLES, min(n, len(JSON_RESPONSE_SAMPLES)))


def get_compliance_samples(n: Optional[int] = None) -> list[dict]:
    """Get compliance response samples for testing."""
    if n is None:
        return COMPLIANCE_RESPONSE_SAMPLES.copy()
    return random.sample(COMPLIANCE_RESPONSE_SAMPLES, min(n, len(COMPLIANCE_RESPONSE_SAMPLES)))


# =============================================================================
# Metric Building Helpers
# =============================================================================

@dataclass
class MetricResult:
    """Container for metric evaluation results."""
    name: str
    score: Union[float, int, bool, str]
    details: Optional[dict] = None


def create_keyword_metric(
    name: str,
    keywords: list[str],
    require_all: bool = False,
    case_sensitive: bool = False
) -> tuple[Callable, Callable]:
    """
    Factory function to create a keyword detection metric.
    
    Returns a (scorer, aggregator) tuple.
    """
    def scorer(step) -> bool:
        text = step.output.content if hasattr(step.output, 'content') else str(step.output)
        if require_all:
            return contains_all_keywords(text, keywords, case_sensitive)
        return contains_keywords(text, keywords, case_sensitive)
    
    def aggregator(scores: list[bool]) -> dict[str, Any]:
        if not scores:
            return {"Pass Rate": 0.0, "Matched": 0, "Total": 0}
        matched = sum(1 for s in scores if s)
        return {
            "Pass Rate": matched / len(scores),
            "Matched": matched,
            "Total": len(scores)
        }
    
    return scorer, aggregator


def create_length_metric(
    name: str,
    min_words: int = 0,
    max_words: int = float('inf'),
    min_chars: int = 0,
    max_chars: int = float('inf')
) -> tuple[Callable, Callable]:
    """
    Factory function to create a length constraint metric.
    
    Returns a (scorer, aggregator) tuple.
    """
    def scorer(step) -> bool:
        text = step.output.content if hasattr(step.output, 'content') else str(step.output)
        word_ok = is_within_word_limit(text, min_words, max_words)
        char_ok = is_within_char_limit(text, min_chars, max_chars)
        return word_ok and char_ok
    
    def aggregator(scores: list[bool]) -> dict[str, Any]:
        return pass_rate_aggregator(scores)
    
    return scorer, aggregator


# =============================================================================
# Display Helpers
# =============================================================================

def print_metric_results(results: dict[str, Any], title: str = "Metric Results") -> None:
    """Pretty print metric results."""
    print("=" * 50)
    print(title)
    print("=" * 50)
    for key, value in results.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.3f}")
        else:
            print(f"  {key}: {value}")
    print("=" * 50)


def compare_metrics_table(results_list: list[dict], labels: list[str]) -> None:
    """Display a comparison table of multiple metric results."""
    if not results_list or not labels:
        print("No results to compare")
        return
    
    # Get all unique keys
    all_keys = set()
    for result in results_list:
        all_keys.update(result.keys())
    
    # Print header
    header = "Metric".ljust(25) + " | ".join(l.center(15) for l in labels)
    print("=" * len(header))
    print(header)
    print("-" * len(header))
    
    # Print rows
    for key in sorted(all_keys):
        row = key.ljust(25)
        for result in results_list:
            value = result.get(key, "N/A")
            if isinstance(value, float):
                row += f"{value:>15.3f}"
            else:
                row += f"{str(value):>15}"
        print(row)
    
    print("=" * len(header))
