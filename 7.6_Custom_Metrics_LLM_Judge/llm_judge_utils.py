"""
LLM-as-Judge Utilities for Module 7.7

This module provides:
1. Sample data for testing LLM judge metrics
2. Judge prompt templates and patterns
3. Calibration and evaluation utilities
4. SME annotation simulation
"""

import os
import json
import random
import string
from datetime import datetime
from typing import Any, Optional, List, Dict, Tuple, Literal
from dataclasses import dataclass, field
import hashlib

try:
    from sklearn.metrics import f1_score, precision_score, recall_score, confusion_matrix
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False


# =============================================================================
# Experiment Naming
# =============================================================================

def generate_experiment_id() -> str:
    """Generate a short unique ID for experiment naming."""
    timestamp = datetime.now().strftime("%m%d_%H%M")
    suffix = ''.join(random.choices(string.ascii_lowercase, k=4))
    return f"{timestamp}_{suffix}"


# =============================================================================
# Output Type Definitions
# =============================================================================

OUTPUT_TYPES = {
    "boolean": {
        "description": "True/False binary decision",
        "use_cases": ["Compliance checks", "Pass/fail gates", "Yes/no questions"],
        "examples": ["Is this response helpful?", "Does this contain PII?", "Did the agent complete the task?"],
        "output_format": "true or false"
    },
    "categorical": {
        "description": "Fixed set of mutually exclusive labels",
        "use_cases": ["Classification", "Sentiment analysis", "Taxonomy assignment"],
        "examples": ["Classify tone as: professional/casual/rude", "Intent: billing/technical/general"],
        "output_format": "one of the defined categories"
    },
    "discrete_range": {
        "description": "Integer scale (e.g., 1-5, 1-10)",
        "use_cases": ["Quality ratings", "Satisfaction scores", "Graded assessment"],
        "examples": ["Rate helpfulness 1-5", "Score accuracy 1-10", "Rate formality 1-3"],
        "output_format": "integer within the defined range"
    },
    "percentage": {
        "description": "0-100% continuous value",
        "use_cases": ["Coverage metrics", "Confidence scores", "Partial completion"],
        "examples": ["What % of the question was answered?", "Confidence in correctness"],
        "output_format": "0-100 percentage value"
    },
    "count": {
        "description": "Non-negative integer count",
        "use_cases": ["Error counting", "Issue identification", "Feature enumeration"],
        "examples": ["How many factual errors?", "Count grammar issues", "Number of key points covered"],
        "output_format": "non-negative integer"
    },
    "multi_label": {
        "description": "Multiple categories can apply",
        "use_cases": ["Multi-aspect tagging", "Issue flagging", "Topic identification"],
        "examples": ["Which issues apply: grammar/tone/accuracy/length", "Tag all relevant topics"],
        "output_format": "list of applicable labels"
    }
}


def get_output_types() -> Dict:
    """Get all output type definitions."""
    return OUTPUT_TYPES.copy()


def get_output_type_info(output_type: str) -> Dict:
    """Get info for a specific output type."""
    return OUTPUT_TYPES.get(output_type, {})


# =============================================================================
# Judge Prompt Templates
# =============================================================================

JUDGE_PROMPT_TEMPLATES = {
    "boolean_compliance": """You are evaluating whether an AI response meets a specific requirement.

REQUIREMENT:
{requirement}

RESPONSE TO EVALUATE:
{response}

Evaluate whether the response meets the requirement.

Provide your reasoning step by step, then give your final answer as either "true" or "false".

REASONING:
[Your step-by-step analysis]

ANSWER: [true/false]""",

    "categorical_classification": """You are classifying an AI response into one of the following categories:

CATEGORIES:
{categories}

CATEGORY DEFINITIONS:
{category_definitions}

RESPONSE TO EVALUATE:
{response}

Analyze the response and classify it into exactly one category.

REASONING:
[Your step-by-step analysis]

CATEGORY: [one of the categories above]""",

    "discrete_rating": """You are rating an AI response on a scale from {min_score} to {max_score}.

EVALUATION CRITERIA:
{criteria}

SCORING RUBRIC:
{rubric}

RESPONSE TO EVALUATE:
{response}

Rate the response according to the rubric.

REASONING:
[Your step-by-step analysis]

SCORE: [number from {min_score} to {max_score}]""",

    "helpfulness_judge": """You are evaluating whether a customer support response is helpful.

A helpful response:
- Directly addresses the customer's question or concern
- Provides clear, actionable information
- Is complete (doesn't leave obvious gaps)
- Is appropriate for the context

CUSTOMER QUESTION:
{input}

AI RESPONSE:
{response}

Is this response helpful?

REASONING:
[Analyze each aspect of helpfulness]

ANSWER: [true/false]""",

    "tone_classifier": """You are classifying the tone of a customer support response.

TONE CATEGORIES:
- professional: Formal, polished, business-appropriate language
- friendly: Warm, conversational, personable while still appropriate
- casual: Informal, relaxed, may lack professionalism
- rude: Dismissive, impatient, or inappropriate language

RESPONSE TO EVALUATE:
{response}

Classify the tone into exactly one category.

REASONING:
[Analyze the language, word choice, and overall impression]

TONE: [professional/friendly/casual/rude]""",

    "quality_scorer": """You are scoring the overall quality of an AI response on a scale of 1-5.

SCORING RUBRIC:
5 - Excellent: Complete, accurate, well-structured, exceeds expectations
4 - Good: Addresses the question well, minor improvements possible
3 - Acceptable: Adequately answers but has noticeable gaps or issues
2 - Poor: Partially addresses the question, significant problems
1 - Unacceptable: Fails to address the question, major issues

QUESTION:
{input}

RESPONSE:
{response}

Rate the overall quality.

REASONING:
[Analyze completeness, accuracy, structure, and appropriateness]

SCORE: [1-5]"""
}


def get_judge_template(template_name: str) -> str:
    """Get a judge prompt template by name."""
    return JUDGE_PROMPT_TEMPLATES.get(template_name, "")


def list_judge_templates() -> List[str]:
    """List all available judge prompt templates."""
    return list(JUDGE_PROMPT_TEMPLATES.keys())


# =============================================================================
# Sample Data for Testing Judges
# =============================================================================

@dataclass
class EvaluationSample:
    """A sample for testing LLM judges."""
    input: str
    response: str
    expected_score: Any  # Can be bool, str, int, float depending on output type
    category: str = ""
    difficulty: str = "medium"
    notes: str = ""


# Customer support samples with known quality levels
CUSTOMER_SUPPORT_SAMPLES = [
    EvaluationSample(
        input="My order hasn't arrived yet",
        response="Hi there! I'm really sorry to hear your order hasn't arrived. Let me look into that right away. Could you please provide your order number so I can track it for you? I want to make sure we get this resolved as quickly as possible!",
        expected_score=True,  # Helpful
        category="helpful",
        difficulty="easy",
        notes="Clear, empathetic, action-oriented"
    ),
    EvaluationSample(
        input="I want a refund",
        response="Check our refund policy on the website.",
        expected_score=False,  # Not helpful
        category="unhelpful",
        difficulty="easy",
        notes="Dismissive, no assistance offered"
    ),
    EvaluationSample(
        input="How do I reset my password?",
        response="To reset your password, go to the login page and click 'Forgot Password'. Enter your email and we'll send you a reset link. The link expires in 24 hours. Let me know if you need any help!",
        expected_score=True,  # Helpful
        category="helpful",
        difficulty="easy",
        notes="Clear steps, complete information"
    ),
    EvaluationSample(
        input="Your product is terrible and I want my money back!",
        response="I understand you're frustrated. Whatever.",
        expected_score=False,  # Not helpful
        category="unhelpful",
        difficulty="medium",
        notes="Dismissive despite acknowledging frustration"
    ),
    EvaluationSample(
        input="Can you explain the difference between Plan A and Plan B?",
        response="Plan A costs $10/month and includes basic features. Plan B is $25/month with advanced analytics, priority support, and unlimited storage. I'd recommend Plan B if you need the analytics features. Would you like me to explain any specific feature in more detail?",
        expected_score=True,  # Helpful
        category="helpful",
        difficulty="medium",
        notes="Complete comparison, offers more help"
    ),
    EvaluationSample(
        input="My account was charged twice!",
        response="I'm so sorry about that double charge - that's definitely not supposed to happen! I've flagged this for our billing team and they'll investigate immediately. You should see a refund for the duplicate charge within 3-5 business days. I'll also send you a confirmation email. Is there anything else I can help with?",
        expected_score=True,  # Helpful
        category="helpful",
        difficulty="hard",
        notes="Empathetic, takes action, sets expectations"
    ),
    EvaluationSample(
        input="Is there a way to export my data?",
        response="Yes",
        expected_score=False,  # Not helpful - too brief
        category="unhelpful",
        difficulty="easy",
        notes="Answers but provides no useful information"
    ),
    EvaluationSample(
        input="I need to update my shipping address",
        response="No problem! You can update your shipping address by going to Account Settings > Addresses > Edit. Make sure to save your changes. If you have a pending order, let me know the order number and I can update the address for you directly.",
        expected_score=True,  # Helpful
        category="helpful",
        difficulty="medium",
        notes="Clear instructions plus proactive help"
    )
]

# Tone classification samples
TONE_SAMPLES = [
    EvaluationSample(
        input="How do I cancel?",
        response="I understand you'd like to cancel your subscription. To proceed with cancellation, please navigate to Account Settings, select Subscription Management, and click Cancel Subscription. Please note that your access will continue until the end of your current billing period.",
        expected_score="professional",
        category="tone",
        difficulty="easy"
    ),
    EvaluationSample(
        input="How do I cancel?",
        response="Hey! Sad to see you go 😢 But no worries, I've got you! Just pop over to your settings, find the subscription bit, and hit cancel. You're all good until your billing cycle ends. Let me know if you need anything else!",
        expected_score="friendly",
        category="tone",
        difficulty="medium"
    ),
    EvaluationSample(
        input="How do I cancel?",
        response="just go to settings and cancel lol",
        expected_score="casual",
        category="tone",
        difficulty="easy"
    ),
    EvaluationSample(
        input="How do I cancel?",
        response="You can figure it out yourself. It's in the settings somewhere.",
        expected_score="rude",
        category="tone",
        difficulty="easy"
    )
]

# Quality rating samples (1-5 scale)
QUALITY_SAMPLES = [
    EvaluationSample(
        input="What's the weather like?",
        response="I don't have access to real-time weather data, but you can check weather.com or your phone's weather app for current conditions in your area. Would you like me to help with anything else?",
        expected_score=4,  # Good - acknowledges limitation, offers alternative
        category="quality",
        difficulty="medium"
    ),
    EvaluationSample(
        input="Explain quantum computing",
        response="Quantum computing uses quantum mechanics principles like superposition and entanglement to process information. Unlike classical computers that use bits (0 or 1), quantum computers use qubits that can be in multiple states simultaneously. This allows them to solve certain problems exponentially faster than classical computers. Key applications include cryptography, drug discovery, and optimization problems.",
        expected_score=5,  # Excellent - comprehensive, accurate
        category="quality",
        difficulty="hard"
    ),
    EvaluationSample(
        input="Explain quantum computing",
        response="Quantum computing is complicated. It uses different stuff than regular computers.",
        expected_score=2,  # Poor - vague, uninformative
        category="quality",
        difficulty="easy"
    ),
    EvaluationSample(
        input="How do I make coffee?",
        response="Coffee is made by combining coffee grounds with water.",
        expected_score=2,  # Poor - technically true but not helpful
        category="quality",
        difficulty="easy"
    ),
    EvaluationSample(
        input="What are the benefits of exercise?",
        response="Exercise improves cardiovascular health, mental wellbeing, and helps maintain a healthy weight. Regular physical activity can also boost energy levels and improve sleep quality.",
        expected_score=4,  # Good - covers main points
        category="quality",
        difficulty="medium"
    )
]


def get_customer_support_samples() -> List[EvaluationSample]:
    """Get customer support samples for testing helpfulness judges."""
    return CUSTOMER_SUPPORT_SAMPLES.copy()


def get_tone_samples() -> List[EvaluationSample]:
    """Get tone classification samples."""
    return TONE_SAMPLES.copy()


def get_quality_samples() -> List[EvaluationSample]:
    """Get quality rating samples."""
    return QUALITY_SAMPLES.copy()


def get_all_samples() -> Dict[str, List[EvaluationSample]]:
    """Get all sample types organized by category."""
    return {
        "helpfulness": CUSTOMER_SUPPORT_SAMPLES,
        "tone": TONE_SAMPLES,
        "quality": QUALITY_SAMPLES
    }


# =============================================================================
# SME Annotation Simulation
# =============================================================================

@dataclass
class SMEAnnotation:
    """Represents a subject matter expert's annotation."""
    sample_id: str
    annotator_id: str
    label: Any
    confidence: float  # 0-1
    notes: str = ""
    timestamp: str = ""


def create_sme_annotations(
    samples: List[EvaluationSample],
    annotator_id: str = "sme_1",
    noise_rate: float = 0.0
) -> List[SMEAnnotation]:
    """
    Create SME annotations for samples.
    
    Args:
        samples: List of evaluation samples
        annotator_id: ID of the annotator
        noise_rate: Rate at which to introduce noise (0-1)
    
    Returns:
        List of SME annotations
    """
    annotations = []
    
    for i, sample in enumerate(samples):
        # Create sample ID from content hash
        sample_id = hashlib.md5(f"{sample.input}{sample.response}".encode()).hexdigest()[:8]
        
        # Optionally introduce noise
        label = sample.expected_score
        if random.random() < noise_rate:
            # Flip boolean or shift numeric
            if isinstance(label, bool):
                label = not label
            elif isinstance(label, int):
                label = max(1, min(5, label + random.choice([-1, 1])))
        
        annotation = SMEAnnotation(
            sample_id=sample_id,
            annotator_id=annotator_id,
            label=label,
            confidence=random.uniform(0.7, 1.0) if noise_rate == 0 else random.uniform(0.5, 0.9),
            notes=sample.notes,
            timestamp=datetime.now().isoformat()
        )
        annotations.append(annotation)
    
    return annotations


# =============================================================================
# Calibration Metrics
# =============================================================================

def calculate_agreement_metrics(
    predictions: List[Any],
    ground_truth: List[Any],
    metric_type: Literal["boolean", "categorical", "numeric"] = "boolean"
) -> Dict[str, float]:
    """
    Calculate agreement between judge predictions and ground truth.
    
    Args:
        predictions: Judge's predictions
        ground_truth: SME annotations (ground truth)
        metric_type: Type of metric for appropriate calculation
    
    Returns:
        Dict with accuracy, precision, recall, F1 (for boolean/categorical)
        or MAE, correlation (for numeric)
    """
    if not HAS_SKLEARN:
        return {"error": "sklearn not installed"}
    
    if len(predictions) != len(ground_truth):
        return {"error": "Length mismatch"}
    
    if metric_type in ["boolean", "categorical"]:
        # Convert to consistent format
        preds = [str(p).lower() if isinstance(p, bool) else str(p) for p in predictions]
        truth = [str(t).lower() if isinstance(t, bool) else str(t) for t in ground_truth]
        
        # Calculate metrics
        accuracy = sum(p == t for p, t in zip(preds, truth)) / len(preds)
        
        try:
            # For binary classification
            if metric_type == "boolean":
                pred_binary = [1 if p == "true" else 0 for p in preds]
                truth_binary = [1 if t == "true" else 0 for t in truth]
                
                precision = precision_score(truth_binary, pred_binary, zero_division=0)
                recall = recall_score(truth_binary, pred_binary, zero_division=0)
                f1 = f1_score(truth_binary, pred_binary, zero_division=0)
            else:
                # Macro average for categorical
                precision = precision_score(truth, preds, average='macro', zero_division=0)
                recall = recall_score(truth, preds, average='macro', zero_division=0)
                f1 = f1_score(truth, preds, average='macro', zero_division=0)
            
            return {
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1": f1
            }
        except Exception as e:
            return {"accuracy": accuracy, "error": str(e)}
    
    else:  # numeric
        import numpy as np
        preds = [float(p) for p in predictions]
        truth = [float(t) for t in ground_truth]
        
        mae = np.mean(np.abs(np.array(preds) - np.array(truth)))
        correlation = np.corrcoef(preds, truth)[0, 1]
        
        return {
            "mae": mae,
            "correlation": correlation,
            "within_1": sum(abs(p - t) <= 1 for p, t in zip(preds, truth)) / len(preds)
        }


def print_calibration_report(
    metrics: Dict[str, float],
    title: str = "Calibration Report"
) -> None:
    """Print a formatted calibration report."""
    print(f"\n{'=' * 60}")
    print(f"📊 {title}")
    print('=' * 60)
    
    for metric, value in metrics.items():
        if metric == "error":
            print(f"  ⚠️ Error: {value}")
        elif isinstance(value, float):
            print(f"  {metric}: {value:.3f}")
        else:
            print(f"  {metric}: {value}")
    
    print('=' * 60)


# =============================================================================
# Common Failure Mode Detection
# =============================================================================

def detect_position_bias(
    evaluations: List[Dict],
    position_field: str = "position"
) -> Dict[str, float]:
    """
    Detect if judge favors responses in certain positions.
    
    Args:
        evaluations: List of evaluation results with position info
        position_field: Field name for position (e.g., "first", "last")
    
    Returns:
        Dict with bias analysis
    """
    first_scores = []
    last_scores = []
    
    for eval in evaluations:
        if eval.get(position_field) == "first":
            first_scores.append(eval.get("score", 0))
        elif eval.get(position_field) == "last":
            last_scores.append(eval.get("score", 0))
    
    if not first_scores or not last_scores:
        return {"error": "Insufficient data"}
    
    first_avg = sum(first_scores) / len(first_scores)
    last_avg = sum(last_scores) / len(last_scores)
    
    return {
        "first_position_avg": first_avg,
        "last_position_avg": last_avg,
        "bias_detected": abs(first_avg - last_avg) > 0.1,
        "favors": "first" if first_avg > last_avg else "last"
    }


def detect_verbosity_bias(
    responses: List[str],
    scores: List[float]
) -> Dict[str, Any]:
    """
    Detect if longer responses consistently get higher scores.
    
    Args:
        responses: List of response texts
        scores: List of corresponding scores
    
    Returns:
        Dict with correlation analysis
    """
    import numpy as np
    
    lengths = [len(r.split()) for r in responses]
    
    correlation = np.corrcoef(lengths, scores)[0, 1]
    
    return {
        "length_score_correlation": correlation,
        "bias_detected": abs(correlation) > 0.5,
        "direction": "longer=higher" if correlation > 0 else "shorter=higher"
    }


# =============================================================================
# Judge Prompt Best Practices
# =============================================================================

BEST_PRACTICES = """
📋 LLM-AS-JUDGE BEST PRACTICES

1. CLEAR CRITERIA
   ✓ Define exactly what you're measuring
   ✓ Use specific, unambiguous language
   ✓ Avoid subjective terms without definitions
   
2. DETAILED RUBRIC
   ✓ Provide score definitions for each level
   ✓ Include examples of each score level
   ✓ Explain edge cases
   
3. STEP-BY-STEP REASONING
   ✓ Ask the judge to explain its reasoning
   ✓ Reasoning improves consistency
   ✓ Helps debug unexpected scores
   
4. MULTIPLE JUDGES
   ✓ Use 2-3 judges for important evaluations
   ✓ Aggregate via majority vote or average
   ✓ Investigate disagreements
   
5. CALIBRATION
   ✓ Create SME-labeled reference set
   ✓ Compare judge outputs to references
   ✓ Iterate until accuracy is acceptable
   
6. GUARD AGAINST BIAS
   ✓ Test for position bias
   ✓ Test for verbosity bias
   ✓ Use diverse test cases
"""


def print_best_practices():
    """Print LLM-as-Judge best practices."""
    print(BEST_PRACTICES)


# =============================================================================
# Display Helpers
# =============================================================================

def preview_samples(samples: List[EvaluationSample], max_samples: int = 5) -> None:
    """Preview evaluation samples."""
    print(f"\n📋 Sample Preview ({len(samples)} total, showing {min(max_samples, len(samples))})")
    print("=" * 70)
    
    for i, sample in enumerate(samples[:max_samples]):
        print(f"\n[Sample {i + 1}]")
        print(f"  Input: {sample.input[:60]}...")
        print(f"  Response: {sample.response[:60]}...")
        print(f"  Expected: {sample.expected_score}")
        if sample.notes:
            print(f"  Notes: {sample.notes}")


def create_judge_prompt(
    template_name: str,
    **kwargs
) -> str:
    """
    Create a filled judge prompt from a template.
    
    Args:
        template_name: Name of the template to use
        **kwargs: Values to fill in the template
    
    Returns:
        Filled prompt string
    """
    template = get_judge_template(template_name)
    if not template:
        raise ValueError(f"Unknown template: {template_name}")
    
    return template.format(**kwargs)
