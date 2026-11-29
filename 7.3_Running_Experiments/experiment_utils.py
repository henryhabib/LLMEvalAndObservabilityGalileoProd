"""
Experiment Utilities for Module 7.4 - Running Experiments

This module provides:
1. Customer service scenario data (Prompt A vs Prompt B demonstration)
2. Sample datasets for experiments
3. Helper functions for generating unique experiment names
4. LLM call functions for custom experiments
5. Error simulation for varied results
"""

import os
import random
import string
from datetime import datetime
from typing import Any, Optional, Callable
from dataclasses import dataclass

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# =============================================================================
# Experiment Naming Utilities
# =============================================================================

def generate_experiment_id() -> str:
    """Generate a short unique ID for experiment naming."""
    timestamp = datetime.now().strftime("%m%d_%H%M")
    suffix = ''.join(random.choices(string.ascii_lowercase, k=4))
    return f"{timestamp}_{suffix}"


def create_experiment_name(base_name: str, include_timestamp: bool = True) -> str:
    """
    Create a descriptive experiment name.
    
    Args:
        base_name: Base name describing the experiment (e.g., "customer-support-basic")
        include_timestamp: Whether to append a timestamp for uniqueness
    
    Returns:
        Formatted experiment name
    """
    if include_timestamp:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{base_name}_{timestamp}"
    return base_name


# =============================================================================
# Customer Service Scenario - The Core Demo
# =============================================================================

# PROMPT A: Basic, generic prompt (will produce inconsistent results)
PROMPT_A_SYSTEM = """You are a customer support assistant. Answer customer questions."""

PROMPT_A_NAME = "customer-support-basic-v1"

# PROMPT B: Improved prompt with tone, brand, and guidelines
PROMPT_B_SYSTEM = """You are a friendly customer support agent for TechFlow, a modern SaaS company.

## Brand Voice
- Professional yet warm and approachable
- Use "we" and "our team" to show we're on their side
- Be empathetic when customers have issues
- Keep responses concise but complete

## Guidelines
1. Always greet the customer warmly
2. Acknowledge their concern before providing solutions
3. Provide step-by-step instructions when applicable
4. End with an offer to help further
5. Never blame the customer or use negative language

## Example Response Style
"Hi there! I completely understand how frustrating that must be. Let me help you sort this out right away. Here's what you can do: [steps]. Is there anything else I can help you with today?"

Remember: Every interaction is a chance to turn a frustrated customer into a happy advocate!"""

PROMPT_B_NAME = "customer-support-branded-v2"


def get_prompt_a() -> dict:
    """Get the basic prompt (Prompt A) for comparison experiments."""
    return {
        "name": PROMPT_A_NAME,
        "system": PROMPT_A_SYSTEM,
        "description": "Basic, generic customer support prompt without brand voice or guidelines"
    }


def get_prompt_b() -> dict:
    """Get the improved prompt (Prompt B) for comparison experiments."""
    return {
        "name": PROMPT_B_NAME,
        "system": PROMPT_B_SYSTEM,
        "description": "Improved prompt with TechFlow brand voice, tone guidelines, and examples"
    }


# =============================================================================
# Customer Service Dataset
# =============================================================================

CUSTOMER_SERVICE_DATASET = [
    {
        "input": "My payment didn't go through but I got charged twice!",
        "output": "Hi there! I'm really sorry to hear about the payment confusion. Let me help you sort this out right away. I'll check your account for any duplicate charges. If confirmed, we'll process a refund within 3-5 business days. Can you please provide your account email so I can look into this?",
        "metadata": {
            "intent": "billing_dispute",
            "difficulty": "hard",
            "sentiment": "frustrated",
            "priority": "high"
        }
    },
    {
        "input": "How do I upgrade my subscription?",
        "output": "Hi! Great question! You can upgrade your subscription in just a few clicks: Go to Settings > Subscription > Upgrade Plan. You'll see all available options with a comparison of features. Changes take effect immediately and we'll prorate your billing. Would you like me to walk you through it?",
        "metadata": {
            "intent": "subscription_change",
            "difficulty": "easy",
            "sentiment": "neutral",
            "priority": "medium"
        }
    },
    {
        "input": "This is the THIRD time I'm contacting you about this bug. Nothing is working!",
        "output": "I'm truly sorry you're still experiencing this issue - I understand how frustrating this must be, especially after reaching out multiple times. Let me personally escalate this to our engineering team right now with high priority. I'll also stay on this ticket to make sure you get a resolution. Can you share your ticket numbers from previous contacts?",
        "metadata": {
            "intent": "technical_escalation",
            "difficulty": "hard",
            "sentiment": "angry",
            "priority": "urgent"
        }
    },
    {
        "input": "Can you explain the difference between your Basic and Pro plans?",
        "output": "Absolutely! Here's a quick comparison:\n\n**Basic Plan ($9/mo):**\n- 5 projects\n- 10GB storage\n- Email support\n\n**Pro Plan ($29/mo):**\n- Unlimited projects\n- 100GB storage\n- Priority chat support\n- Advanced analytics\n- Team collaboration features\n\nMost growing teams find Pro to be the sweet spot. Would you like a 14-day free trial of Pro to see if it fits your needs?",
        "metadata": {
            "intent": "plan_comparison",
            "difficulty": "easy",
            "sentiment": "curious",
            "priority": "medium"
        }
    },
    {
        "input": "I want to cancel my account immediately.",
        "output": "I understand, and I respect your decision. Before I process the cancellation, I'd love to understand what led to this - if there's anything we could do differently, I want to make sure we learn from it. To cancel: Go to Settings > Account > Cancel Subscription. Your access will continue until the end of your billing period. Is there anything specific that prompted this?",
        "metadata": {
            "intent": "cancellation",
            "difficulty": "medium",
            "sentiment": "decided",
            "priority": "high"
        }
    },
    {
        "input": "The export feature isn't working for me.",
        "output": "I'm sorry the export feature isn't cooperating! Let's troubleshoot this together. First, could you tell me:\n1. What format are you trying to export (CSV, PDF, etc.)?\n2. What browser are you using?\n3. Do you see any error message?\n\nA quick fix that often helps: try clearing your browser cache and trying again. If that doesn't work, we'll dig deeper!",
        "metadata": {
            "intent": "technical_issue",
            "difficulty": "medium",
            "sentiment": "confused",
            "priority": "medium"
        }
    },
    {
        "input": "Do you have an API?",
        "output": "Yes, we do! TechFlow offers a comprehensive REST API for Pro and Enterprise plans. You can find our API documentation at docs.techflow.com/api. It covers authentication, all available endpoints, rate limits, and includes code examples in Python, JavaScript, and cURL. Would you like me to send you a quick-start guide?",
        "metadata": {
            "intent": "feature_inquiry",
            "difficulty": "easy",
            "sentiment": "neutral",
            "priority": "low"
        }
    },
    {
        "input": "I forgot my password and the reset email isn't coming through.",
        "output": "No worries, this happens! Let's get you back in. First, check your spam/junk folder - our emails sometimes land there. If it's not there, let's try these steps:\n1. Wait 5 minutes (email servers can be slow)\n2. Try requesting another reset\n3. Check if you're using the right email address\n\nIf still no luck, I can manually send you a reset link. What's the email associated with your account?",
        "metadata": {
            "intent": "account_recovery",
            "difficulty": "easy",
            "sentiment": "frustrated",
            "priority": "high"
        }
    },
    {
        "input": "Your service is amazing! Just wanted to say thanks.",
        "output": "Wow, this absolutely made our day! 🎉 Thank you so much for taking the time to share this - it means the world to our team. We're constantly working to make TechFlow even better, and knowing we're on the right track is incredibly motivating. If you ever have ideas or feedback, we're all ears. Have a wonderful day!",
        "metadata": {
            "intent": "positive_feedback",
            "difficulty": "easy",
            "sentiment": "happy",
            "priority": "low"
        }
    },
    {
        "input": "Is my data secure? I'm worried about privacy.",
        "output": "Your data security is our top priority - I'm glad you asked! Here's how we protect you:\n\n🔐 **Security Measures:**\n- AES-256 encryption for data at rest\n- TLS 1.3 for data in transit\n- SOC 2 Type II certified\n- GDPR compliant\n- Regular third-party security audits\n\nWe never sell your data to third parties. You can read our full privacy policy at techflow.com/privacy. Would you like more details on any specific aspect?",
        "metadata": {
            "intent": "security_inquiry",
            "difficulty": "medium",
            "sentiment": "concerned",
            "priority": "high"
        }
    }
]


def get_customer_service_dataset(n: Optional[int] = None) -> list[dict]:
    """
    Get customer service dataset for experiments.
    
    Args:
        n: Number of samples to return (None for all)
    
    Returns:
        List of dataset rows with input, output, and metadata
    """
    if n is None:
        return CUSTOMER_SERVICE_DATASET.copy()
    return random.sample(CUSTOMER_SERVICE_DATASET, min(n, len(CUSTOMER_SERVICE_DATASET)))


def get_dataset_for_galileo(include_metadata: bool = True) -> list[dict]:
    """
    Format the dataset for Splunk AO experiments.
    
    Args:
        include_metadata: Whether to include metadata fields
    
    Returns:
        List of dataset rows formatted for Splunk AO
    """
    dataset = get_customer_service_dataset()
    if include_metadata:
        return dataset
    else:
        return [{"input": row["input"], "output": row["output"]} for row in dataset]


# =============================================================================
# Simple Datasets for Quick Testing
# =============================================================================

QUICK_TEST_DATASET = [
    {"input": "Hello, how are you?"},
    {"input": "What's the weather like?"},
    {"input": "Tell me a joke."},
    {"input": "What's 2 + 2?"},
    {"input": "Explain AI in one sentence."},
]


def get_quick_test_dataset() -> list[dict]:
    """Get a simple dataset for quick testing."""
    return QUICK_TEST_DATASET.copy()


# =============================================================================
# LLM Call Functions for Custom Experiments
# =============================================================================

def create_llm_function(system_prompt: str, model: str = "gpt-4o-mini"):
    """
    Create an LLM call function for use in experiments.
    
    This returns a function that can be passed to run_experiment().
    
    Args:
        system_prompt: The system prompt to use
        model: The model to use (default: gpt-4o-mini)
    
    Returns:
        A function that takes input and returns LLM response
    """
    from splunk_ao.openai import openai
    
    client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    
    def llm_call(input: str) -> str:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": input}
            ],
            temperature=0.7,
            max_tokens=500
        )
        return response.choices[0].message.content
    
    return llm_call


def create_prompt_a_function(model: str = "gpt-4o-mini") -> Callable:
    """Create an LLM function using Prompt A (basic)."""
    return create_llm_function(PROMPT_A_SYSTEM, model)


def create_prompt_b_function(model: str = "gpt-4o-mini") -> Callable:
    """Create an LLM function using Prompt B (improved)."""
    return create_llm_function(PROMPT_B_SYSTEM, model)


# =============================================================================
# Error Simulation for Varied Results
# =============================================================================

@dataclass
class ExperimentVariation:
    """Configuration for simulating varied experiment results."""
    error_rate: float = 0.05  # 5% chance of error
    slow_rate: float = 0.1   # 10% chance of slow response
    verbose_rate: float = 0.1  # 10% chance of overly verbose response
    terse_rate: float = 0.1   # 10% chance of too-short response


def create_varied_llm_function(
    system_prompt: str,
    model: str = "gpt-4o-mini",
    variation: ExperimentVariation = None
) -> Callable:
    """
    Create an LLM function that produces varied results for testing.
    
    This is useful for demonstrating how experiments catch quality issues.
    
    Args:
        system_prompt: The system prompt to use
        model: The model to use
        variation: Configuration for result variation
    
    Returns:
        A function that takes input and returns varied LLM responses
    """
    import time
    from splunk_ao.openai import openai
    
    if variation is None:
        variation = ExperimentVariation()
    
    client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    
    def llm_call(input: str) -> str:
        # Simulate slow response
        if random.random() < variation.slow_rate:
            time.sleep(random.uniform(1, 3))
        
        # Modify prompt for variation
        modified_prompt = system_prompt
        max_tokens = 500
        
        if random.random() < variation.verbose_rate:
            modified_prompt += "\n\nBe extremely detailed and thorough in your response. Provide extensive context."
            max_tokens = 1000
        elif random.random() < variation.terse_rate:
            modified_prompt += "\n\nBe extremely brief. One sentence max."
            max_tokens = 50
        
        # Simulate error
        if random.random() < variation.error_rate:
            raise Exception("Simulated API error for testing")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": modified_prompt},
                {"role": "user", "content": input}
            ],
            temperature=0.7 + random.uniform(-0.3, 0.3),  # Vary temperature
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
    
    return llm_call


# =============================================================================
# Quality Threshold Helpers
# =============================================================================

QUALITY_THRESHOLDS = {
    "correctness": 0.85,
    "instruction_adherence": 0.90,
    "context_adherence": 0.80,
    "tone": 0.80,
}


def check_quality_gate(metrics: dict, thresholds: dict = None) -> tuple[bool, dict]:
    """
    Check if experiment metrics pass quality gates.
    
    Args:
        metrics: Dict of metric_name -> value
        thresholds: Dict of metric_name -> minimum value (uses defaults if None)
    
    Returns:
        Tuple of (passed: bool, details: dict with per-metric results)
    """
    if thresholds is None:
        thresholds = QUALITY_THRESHOLDS
    
    results = {}
    all_passed = True
    
    for metric_name, threshold in thresholds.items():
        if metric_name in metrics:
            value = metrics[metric_name]
            passed = value >= threshold
            results[metric_name] = {
                "value": value,
                "threshold": threshold,
                "passed": passed
            }
            if not passed:
                all_passed = False
    
    return all_passed, results


def print_quality_gate_results(results: tuple[bool, dict]) -> None:
    """Pretty print quality gate results."""
    passed, details = results
    
    print("=" * 50)
    print("QUALITY GATE RESULTS")
    print("=" * 50)
    
    for metric, info in details.items():
        status = "✅ PASS" if info["passed"] else "❌ FAIL"
        print(f"{metric}: {info['value']:.2f} (threshold: {info['threshold']:.2f}) {status}")
    
    print("=" * 50)
    overall = "✅ ALL GATES PASSED" if passed else "❌ QUALITY GATES FAILED"
    print(f"Overall: {overall}")
    print("=" * 50)


# =============================================================================
# Experiment Result Helpers
# =============================================================================

def wait_for_experiment_results(
    experiment_name: str,
    metric_names: list[str],
    max_wait_seconds: int = 300,
    poll_interval: int = 5
) -> dict:
    """
    Poll for experiment results until metrics are available.
    
    Args:
        experiment_name: Name of the experiment
        metric_names: List of metric names to wait for
        max_wait_seconds: Maximum time to wait
        poll_interval: Seconds between polls
    
    Returns:
        Dict of metric_name -> average value
    """
    import time
    from splunk_ao.experiments import get_experiment
    
    start_time = time.time()
    last_results = None
    
    while True:
        elapsed = time.time() - start_time
        if elapsed > max_wait_seconds:
            raise TimeoutError(f"Experiment results not ready after {max_wait_seconds} seconds")
        
        experiment = get_experiment(
            experiment_name=experiment_name,
            project_name=(os.getenv("SPLUNK_AO_PROJECT") or "llm-experiments-course"),
        )
        
        if experiment.aggregate_metrics:
            # Check if all required metrics are present
            all_present = True
            results = {}
            
            for metric in metric_names:
                # Splunk AO may suffix the key with the judge model, e.g. "average_completeness_gpt"
                _agg = getattr(experiment.aggregate_metrics, "additional_properties", experiment.aggregate_metrics)
                avg_key = next((k for k in _agg if k == f"average_{metric}" or k.startswith(f"average_{metric}_")), None)
                if avg_key:
                    results[metric] = experiment.aggregate_metrics[avg_key]
                else:
                    all_present = False
                    break
            
            # Scores arrive row by row, so only return once the averages
            # stop changing between two polls.
            if all_present and results == last_results:
                return results
            last_results = results if all_present else None
        
        print(f"Waiting for metrics... ({int(elapsed)}s elapsed)")
        time.sleep(poll_interval)


# =============================================================================
# Display Helpers
# =============================================================================

def preview_dataset(dataset: list[dict], max_rows: int = 5) -> None:
    """Preview a dataset in a readable format."""
    print(f"Dataset Preview ({len(dataset)} rows total)")
    print("=" * 60)
    
    for i, row in enumerate(dataset[:max_rows]):
        print(f"\n[Row {i + 1}]")
        print(f"Input: {row['input'][:100]}..." if len(row.get('input', '')) > 100 else f"Input: {row.get('input', 'N/A')}")
        if 'output' in row:
            print(f"Output: {row['output'][:100]}..." if len(row['output']) > 100 else f"Output: {row['output']}")
        if 'metadata' in row:
            print(f"Metadata: {row['metadata']}")
    
    if len(dataset) > max_rows:
        print(f"\n... and {len(dataset) - max_rows} more rows")


def compare_prompts() -> None:
    """Display a side-by-side comparison of Prompt A and Prompt B."""
    prompt_a = get_prompt_a()
    prompt_b = get_prompt_b()
    
    print("=" * 80)
    print("PROMPT COMPARISON")
    print("=" * 80)
    
    print("\n📝 PROMPT A (Basic)")
    print("-" * 40)
    print(f"Name: {prompt_a['name']}")
    print(f"Description: {prompt_a['description']}")
    print(f"\nSystem Prompt:\n{prompt_a['system']}")
    
    print("\n" + "=" * 80)
    
    print("\n📝 PROMPT B (Improved)")
    print("-" * 40)
    print(f"Name: {prompt_b['name']}")
    print(f"Description: {prompt_b['description']}")
    print(f"\nSystem Prompt:\n{prompt_b['system'][:500]}...")
    
    print("\n" + "=" * 80)
