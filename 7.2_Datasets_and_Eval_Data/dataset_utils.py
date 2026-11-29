"""
Dataset Utilities for Module 7.2

Helper functions for creating, manipulating, and demonstrating
dataset operations with Splunk AO.
"""

import os
import json
import random
import string
from datetime import datetime, timedelta
from typing import Any, Optional
import pandas as pd


# =============================================================================
# Sample Data Generators
# =============================================================================

CUSTOMER_SUPPORT_TEMPLATES = [
    {
        "input": "How do I reset my password?",
        "output": "To reset your password, go to Settings > Security > Reset Password. You'll receive an email with a reset link.",
        "metadata": {"intent": "password_reset", "difficulty": "easy", "domain": "account"}
    },
    {
        "input": "My order hasn't arrived yet. Order #12345",
        "output": "I can see your order #12345 was shipped on Monday and is expected to arrive by Friday. Would you like me to provide tracking details?",
        "metadata": {"intent": "order_tracking", "difficulty": "easy", "domain": "orders"}
    },
    {
        "input": "I want a refund for my purchase",
        "output": "I'd be happy to help with your refund. Could you please provide your order number? Refunds typically process within 5-7 business days.",
        "metadata": {"intent": "refund_request", "difficulty": "medium", "domain": "orders"}
    },
    {
        "input": "The product I received is damaged",
        "output": "I'm sorry to hear your product arrived damaged. Please send photos of the damage to support@example.com and we'll arrange a replacement or refund within 24 hours.",
        "metadata": {"intent": "damaged_product", "difficulty": "medium", "domain": "orders"}
    },
    {
        "input": "Can I change my subscription plan?",
        "output": "Yes! You can change your subscription plan anytime in Account Settings > Subscription. Changes take effect at the start of your next billing cycle.",
        "metadata": {"intent": "subscription_change", "difficulty": "easy", "domain": "billing"}
    },
    {
        "input": "Why was I charged twice this month?",
        "output": "I apologize for the confusion. Let me check your billing history. If there was an error, we'll refund the duplicate charge within 3-5 business days.",
        "metadata": {"intent": "billing_dispute", "difficulty": "hard", "domain": "billing"}
    },
    {
        "input": "How do I cancel my account?",
        "output": "To cancel your account, go to Settings > Account > Cancel Subscription. Your access will continue until the end of your current billing period.",
        "metadata": {"intent": "account_cancellation", "difficulty": "easy", "domain": "account"}
    },
    {
        "input": "The app keeps crashing on my phone",
        "output": "I'm sorry you're experiencing crashes. Please try: 1) Update to the latest app version, 2) Clear the app cache, 3) Restart your device. If issues persist, contact technical support.",
        "metadata": {"intent": "technical_issue", "difficulty": "hard", "domain": "technical"}
    },
    {
        "input": "Do you ship internationally?",
        "output": "Yes, we ship to over 50 countries! International shipping typically takes 7-14 business days. Shipping costs are calculated at checkout based on your location.",
        "metadata": {"intent": "shipping_inquiry", "difficulty": "easy", "domain": "orders"}
    },
    {
        "input": "I forgot my username",
        "output": "No problem! Enter the email address associated with your account on the login page and click 'Forgot Username'. We'll send your username to that email.",
        "metadata": {"intent": "account_recovery", "difficulty": "easy", "domain": "account"}
    }
]

QA_TEMPLATES = [
    {
        "input": "What is the capital of France?",
        "output": "Paris",
        "metadata": {"category": "geography", "difficulty": "easy"}
    },
    {
        "input": "Explain the concept of photosynthesis in simple terms.",
        "output": "Photosynthesis is the process plants use to convert sunlight, water, and carbon dioxide into food (glucose) and oxygen. It happens in the green parts of plants, mainly the leaves.",
        "metadata": {"category": "science", "difficulty": "medium"}
    },
    {
        "input": "What are the main causes of climate change?",
        "output": "The main causes of climate change are: 1) Burning fossil fuels (coal, oil, gas), 2) Deforestation, 3) Industrial processes, 4) Agriculture and livestock. These activities release greenhouse gases that trap heat in the atmosphere.",
        "metadata": {"category": "science", "difficulty": "medium"}
    },
    {
        "input": "How does a blockchain work?",
        "output": "A blockchain is a distributed digital ledger that records transactions across many computers. Each 'block' contains transaction data and is linked to the previous block, forming a 'chain'. This makes it very difficult to alter past records.",
        "metadata": {"category": "technology", "difficulty": "hard"}
    },
    {
        "input": "What is the difference between machine learning and deep learning?",
        "output": "Machine learning is a subset of AI where computers learn from data. Deep learning is a subset of machine learning that uses neural networks with many layers. Deep learning can automatically discover features in data, while traditional ML often requires manual feature engineering.",
        "metadata": {"category": "technology", "difficulty": "hard"}
    }
]

CLASSIFICATION_TEMPLATES = [
    {
        "input": "I love this product! Best purchase ever!",
        "output": {"label": "positive", "confidence": 0.95},
        "metadata": {"category": "sentiment", "source": "review"}
    },
    {
        "input": "Terrible experience. Would not recommend.",
        "output": {"label": "negative", "confidence": 0.92},
        "metadata": {"category": "sentiment", "source": "review"}
    },
    {
        "input": "The product is okay, nothing special.",
        "output": {"label": "neutral", "confidence": 0.78},
        "metadata": {"category": "sentiment", "source": "review"}
    },
    {
        "input": "URGENT: Your account has been compromised! Click here now!",
        "output": {"label": "spam", "confidence": 0.99},
        "metadata": {"category": "spam_detection", "source": "email"}
    },
    {
        "input": "Meeting rescheduled to 3pm tomorrow.",
        "output": {"label": "not_spam", "confidence": 0.97},
        "metadata": {"category": "spam_detection", "source": "email"}
    }
]

RAG_TEMPLATES = [
    {
        "input": "What is Splunk AO's approach to LLM observability?",
        "context": "Splunk AO provides comprehensive LLM observability through logging, metrics, and experiments. The platform supports manual and automatic logging, various span types for different operations, and integrates with major LLM providers.",
        "output": "Splunk AO provides LLM observability through comprehensive logging (manual and automatic), metrics collection, and an experiments framework. It supports various span types and integrates with major LLM providers.",
        "metadata": {"domain": "product", "has_context": True}
    },
    {
        "input": "How do I create a dataset in Splunk AO?",
        "context": "Datasets in Splunk AO can be created via the Console UI or programmatically through the SDK. The Console is best for small datasets and quick edits, while the SDK is better for bulk operations and automation.",
        "output": "You can create datasets in Splunk AO either through the Console UI (best for small datasets and quick edits) or programmatically via the SDK (better for bulk operations and automation).",
        "metadata": {"domain": "product", "has_context": True}
    }
]

AGENT_TEMPLATES = [
    {
        "input": {
            "goal": "Book a flight from NYC to London for next Monday",
            "constraints": ["budget under $1000", "direct flight preferred"]
        },
        "output": {
            "status": "completed",
            "actions_taken": ["searched flights", "filtered by price", "selected direct flight", "initiated booking"],
            "final_state": "Flight booked: NYC-LHR, Monday 10am, $850"
        },
        "metadata": {"task_type": "booking", "complexity": "medium"}
    },
    {
        "input": {
            "goal": "Summarize today's tech news",
            "constraints": ["focus on AI topics", "max 3 bullet points"]
        },
        "output": {
            "status": "completed",
            "actions_taken": ["fetched news", "filtered AI topics", "generated summary"],
            "final_state": "Summary: 1) New GPT model released, 2) AI regulation debate continues, 3) Tech layoffs slow down"
        },
        "metadata": {"task_type": "research", "complexity": "easy"}
    }
]


def get_sample_customer_support_data(n: int = 10) -> list[dict]:
    """Generate sample customer support dataset."""
    data = []
    for i in range(n):
        template = random.choice(CUSTOMER_SUPPORT_TEMPLATES)
        row = {
            "input": template["input"],
            "output": template["output"],
            **template["metadata"],
            "row_id": f"cs_{i+1:03d}"
        }
        data.append(row)
    return data


def get_sample_qa_data(n: int = 5) -> list[dict]:
    """Generate sample Q&A dataset."""
    data = []
    for i in range(min(n, len(QA_TEMPLATES))):
        template = QA_TEMPLATES[i]
        row = {
            "input": template["input"],
            "output": template["output"],
            **template["metadata"],
            "row_id": f"qa_{i+1:03d}"
        }
        data.append(row)
    return data


def get_sample_classification_data(n: int = 5) -> list[dict]:
    """Generate sample classification dataset."""
    data = []
    for i in range(min(n, len(CLASSIFICATION_TEMPLATES))):
        template = CLASSIFICATION_TEMPLATES[i]
        row = {
            "input": template["input"],
            "output": json.dumps(template["output"]),  # JSON string for structured output
            **template["metadata"],
            "row_id": f"class_{i+1:03d}"
        }
        data.append(row)
    return data


def get_sample_rag_data(n: int = 2) -> list[dict]:
    """Generate sample RAG dataset with context."""
    data = []
    for i in range(min(n, len(RAG_TEMPLATES))):
        template = RAG_TEMPLATES[i]
        row = {
            "input": template["input"],
            "context": template["context"],
            "output": template["output"],
            **template["metadata"],
            "row_id": f"rag_{i+1:03d}"
        }
        data.append(row)
    return data


def get_sample_agent_data(n: int = 2) -> list[dict]:
    """Generate sample agent workflow dataset."""
    data = []
    for i in range(min(n, len(AGENT_TEMPLATES))):
        template = AGENT_TEMPLATES[i]
        row = {
            "input": json.dumps(template["input"]),  # JSON string for structured input
            "output": json.dumps(template["output"]),  # JSON string for structured output
            **template["metadata"],
            "row_id": f"agent_{i+1:03d}"
        }
        data.append(row)
    return data


# =============================================================================
# Dataset ID Generator
# =============================================================================

def generate_dataset_id(prefix: str = "ds") -> str:
    """Generate a unique dataset ID."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    return f"{prefix}_{timestamp}_{random_suffix}"


# =============================================================================
# Metadata Helpers
# =============================================================================

DIFFICULTY_LEVELS = ["easy", "medium", "hard"]
DOMAINS = ["account", "billing", "orders", "technical", "general"]
LANGUAGES = ["en", "es", "fr", "de", "zh"]
INTENT_TYPES = [
    "password_reset", "order_tracking", "refund_request", 
    "billing_dispute", "technical_issue", "general_inquiry"
]


def add_random_metadata(data: list[dict], include_synthetic: bool = False) -> list[dict]:
    """Add random metadata fields to dataset rows for demonstration."""
    enriched_data = []
    for row in data:
        enriched_row = row.copy()
        # Add metadata if not present
        if "difficulty" not in enriched_row:
            enriched_row["difficulty"] = random.choice(DIFFICULTY_LEVELS)
        if "language" not in enriched_row:
            enriched_row["language"] = "en"  # Default to English
        if "timestamp" not in enriched_row:
            # Random timestamp in the last 30 days
            days_ago = random.randint(0, 30)
            enriched_row["timestamp"] = (datetime.now() - timedelta(days=days_ago)).isoformat()
        if include_synthetic:
            enriched_row["synthetic"] = random.choice([True, False])
        enriched_data.append(enriched_row)
    return enriched_data


# =============================================================================
# File I/O Helpers
# =============================================================================

def save_to_csv(data: list[dict], filepath: str) -> None:
    """Save dataset to CSV file."""
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)
    print(f"Saved {len(data)} rows to {filepath}")


def save_to_json(data: list[dict], filepath: str, pretty: bool = True) -> None:
    """Save dataset to JSON file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        if pretty:
            json.dump(data, f, indent=2, ensure_ascii=False)
        else:
            json.dump(data, f, ensure_ascii=False)
    print(f"Saved {len(data)} rows to {filepath}")


def load_from_csv(filepath: str) -> list[dict]:
    """Load dataset from CSV file."""
    df = pd.read_csv(filepath)
    return df.to_dict('records')


def load_from_json(filepath: str) -> list[dict]:
    """Load dataset from JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


# =============================================================================
# Validation Helpers
# =============================================================================

def validate_dataset_row(row: dict, required_fields: list[str] = None) -> tuple[bool, list[str]]:
    """
    Validate a dataset row has required fields.
    Returns (is_valid, list_of_errors).
    """
    if required_fields is None:
        required_fields = ["input"]  # Minimum requirement
    
    errors = []
    for field in required_fields:
        if field not in row:
            errors.append(f"Missing required field: {field}")
        elif row[field] is None or (isinstance(row[field], str) and row[field].strip() == ""):
            errors.append(f"Empty value for required field: {field}")
    
    return len(errors) == 0, errors


def validate_dataset(data: list[dict], required_fields: list[str] = None) -> dict:
    """
    Validate an entire dataset.
    Returns validation summary.
    """
    results = {
        "total_rows": len(data),
        "valid_rows": 0,
        "invalid_rows": 0,
        "errors": []
    }
    
    for i, row in enumerate(data):
        is_valid, errors = validate_dataset_row(row, required_fields)
        if is_valid:
            results["valid_rows"] += 1
        else:
            results["invalid_rows"] += 1
            for error in errors:
                results["errors"].append(f"Row {i}: {error}")
    
    return results


# =============================================================================
# Display Helpers
# =============================================================================

def preview_dataset(data: list[dict], n: int = 3, max_width: int = 50) -> None:
    """Print a preview of the dataset."""
    print(f"\n📊 Dataset Preview ({len(data)} total rows)")
    print("=" * 60)
    
    for i, row in enumerate(data[:n]):
        print(f"\n--- Row {i+1} ---")
        for key, value in row.items():
            value_str = str(value)
            if len(value_str) > max_width:
                value_str = value_str[:max_width] + "..."
            print(f"  {key}: {value_str}")
    
    if len(data) > n:
        print(f"\n... and {len(data) - n} more rows")


def summarize_metadata(data: list[dict], metadata_fields: list[str]) -> dict:
    """Summarize metadata field distributions."""
    summary = {}
    for field in metadata_fields:
        values = [row.get(field) for row in data if field in row]
        if values:
            from collections import Counter
            summary[field] = dict(Counter(values))
    return summary


# =============================================================================
# Synthetic Data Generation Helpers
# =============================================================================

def generate_synthetic_variations(
    base_input: str,
    n_variations: int = 3,
    variation_types: list[str] = None
) -> list[str]:
    """
    Generate simple variations of an input for synthetic data.
    (In production, you'd use an LLM for this.)
    """
    if variation_types is None:
        variation_types = ["rephrase", "formal", "casual"]
    
    variations = []
    prefixes = {
        "rephrase": ["Can you tell me ", "I'd like to know ", "Please explain "],
        "formal": ["I would appreciate if you could ", "Could you kindly ", "I request information regarding "],
        "casual": ["Hey, ", "Quick question - ", "So, "]
    }
    
    for i in range(n_variations):
        vtype = variation_types[i % len(variation_types)]
        prefix = random.choice(prefixes.get(vtype, [""]))
        # Simple variation - in production use an LLM
        variation = prefix + base_input.lower().lstrip("how do i ").lstrip("what is ")
        variations.append(variation)
    
    return variations


# =============================================================================
# Example Usage (when run directly)
# =============================================================================

if __name__ == "__main__":
    print("Dataset Utilities Demo")
    print("=" * 40)
    
    # Generate sample data
    cs_data = get_sample_customer_support_data(5)
    print("\n✅ Generated customer support data:")
    preview_dataset(cs_data)
    
    # Add metadata
    enriched = add_random_metadata(cs_data, include_synthetic=True)
    print("\n✅ Enriched with metadata:")
    preview_dataset(enriched, n=2)
    
    # Validate
    validation = validate_dataset(enriched, required_fields=["input", "output"])
    print(f"\n✅ Validation: {validation['valid_rows']}/{validation['total_rows']} valid")
    
    # Summarize metadata
    summary = summarize_metadata(enriched, ["difficulty", "domain", "synthetic"])
    print(f"\n✅ Metadata summary: {summary}")
