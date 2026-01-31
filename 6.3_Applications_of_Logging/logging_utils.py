"""
Logging Utilities for Section 6.3 - Applications of Logging

This module provides:
1. Simulation utilities for generating varied log data
2. Tagging strategy helpers
3. Metadata generators for different scenarios
4. Error simulation configurations
"""

import os
import random
import time
import uuid
import json
from datetime import datetime
from typing import Optional, Dict, List, Any, Tuple
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# =============================================================================
# Sample Data for Realistic Simulations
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
    "What is the theory of relativity?",
    "Explain how search engines work.",
    "What are the causes of inflation?",
    "How do electric vehicles work?",
    "What is the difference between HTTP and HTTPS?",
    "What's the weather forecast for today?",
    "Calculate 15% tip on $85",
    "Search for recent AI developments",
    "What is the stock price of Tesla?",
    "How many calories in a banana?",
]

SAMPLE_LONG_QUESTIONS = [
    """I'm working on a research project about the intersection of artificial intelligence 
    and healthcare. Could you explain in detail how machine learning algorithms are being 
    used for medical diagnosis, including specific examples of successful implementations, 
    the challenges faced in terms of data privacy and model interpretability, and what 
    the future might hold for AI-assisted medical decision-making?""",
    
    """Please provide a comprehensive analysis of renewable energy sources including 
    solar, wind, hydroelectric, and geothermal power. For each, discuss the technology 
    behind it, current global adoption rates, cost trends over the past decade, 
    environmental impact (both positive and negative), and projected growth through 2050.""",
    
    """I need to understand the evolution of programming paradigms from procedural to 
    object-oriented to functional programming. Please explain each paradigm in detail, 
    provide examples of languages that exemplify each approach, discuss the strengths 
    and weaknesses of each, and when you would choose one over another in modern 
    software development.""",
]

SAMPLE_RESPONSES = [
    "The capital of France is Paris. Paris is known for the Eiffel Tower and is a major cultural center.",
    "Quantum computing uses quantum bits or qubits that can exist in multiple states simultaneously, enabling parallel processing of complex calculations.",
    "Neural networks learn through a process called backpropagation, adjusting weights based on the error between predicted and actual outputs.",
    "Renewable energy provides clean power, reduces carbon emissions, and offers long-term cost savings compared to fossil fuels.",
    "The internet evolved from ARPANET in the 1960s, through the creation of TCP/IP, to the World Wide Web in 1989.",
]

SAMPLE_LONG_RESPONSES = [
    """Machine learning in healthcare represents one of the most promising applications 
    of AI technology. Here's a comprehensive overview:

    **Current Applications:**
    1. Medical Imaging: Deep learning models analyze X-rays, MRIs, and CT scans with 
       accuracy rivaling human radiologists. Notable examples include Google's DeepMind 
       detecting eye diseases and Stanford's AI identifying skin cancer.
    
    2. Predictive Analytics: ML algorithms predict patient readmission risks, sepsis 
       onset, and disease progression, enabling proactive interventions.
    
    3. Drug Discovery: AI accelerates the identification of potential drug candidates, 
       reducing development timelines from years to months.
    
    **Challenges:**
    - Data Privacy: Healthcare data is highly sensitive, requiring strict compliance 
      with HIPAA and GDPR regulations.
    - Model Interpretability: "Black box" models are difficult to explain to clinicians 
      and patients, limiting adoption in critical decisions.
    - Bias: Training data may not represent diverse populations, leading to disparities 
      in model performance across demographic groups.
    
    **Future Outlook:**
    The integration of AI in healthcare is expected to grow significantly, with 
    personalized medicine, remote monitoring, and AI-assisted surgery becoming 
    mainstream by 2030.""",
]

SAMPLE_DOCUMENTS = [
    {
        "content": "Artificial Intelligence has transformed numerous industries. Machine learning enables computers to learn from data without explicit programming.",
        "source": "ai_overview.pdf",
        "page": 1
    },
    {
        "content": "Climate change is driven by greenhouse gas emissions, primarily carbon dioxide from burning fossil fuels. The Paris Agreement aims to limit warming to 1.5°C.",
        "source": "climate_report.pdf",
        "page": 5
    },
    {
        "content": "The history of computing spans from mechanical calculators to quantum computers. Moore's Law predicted the doubling of transistors every two years.",
        "source": "computing_history.pdf",
        "page": 12
    },
    {
        "content": "Healthcare AI applications include diagnosis assistance, drug discovery, and patient monitoring. Ethical considerations include privacy and algorithmic bias.",
        "source": "healthcare_ai.pdf",
        "page": 3
    },
]


# =============================================================================
# Tagging Strategy Constants
# =============================================================================

ENVIRONMENTS = ["development", "staging", "production"]
USER_SEGMENTS = ["free", "premium", "enterprise", "vip", "trial"]
AGENT_VERSIONS = ["v1.0.0", "v1.1.0", "v2.0.0", "v2.1.0-beta"]
EXPERIMENT_IDS = ["exp-baseline", "exp-variant-a", "exp-variant-b", "exp-control"]
FEATURE_FLAGS = {
    "new_retriever": [True, False],
    "enhanced_prompts": [True, False],
    "tool_v2": [True, False],
    "streaming": [True, False],
}
REGIONS = ["us-east-1", "us-west-2", "eu-west-1", "ap-southeast-1"]


# =============================================================================
# Performance & Error Categories
# =============================================================================

LATENCY_BUCKETS = {
    "fast": (50, 200),       # 50-200ms
    "normal": (200, 800),    # 200-800ms
    "slow": (800, 2000),     # 800ms-2s
    "very_slow": (2000, 5000),  # 2-5s
    "timeout": (5000, 10000),   # 5-10s
}

TOKEN_BUCKETS = {
    "tiny": (10, 50),
    "small": (50, 200),
    "medium": (200, 500),
    "large": (500, 1500),
    "very_large": (1500, 4000),
}

ERROR_TYPES = [
    ("api_error", "Service temporarily unavailable"),
    ("rate_limit", "Rate limit exceeded. Please retry after 60 seconds."),
    ("timeout", "Request timed out after 30 seconds"),
    ("context_length", "Input exceeds maximum context length of 8192 tokens"),
    ("invalid_request", "Invalid request format"),
    ("content_filter", "Response blocked by content filter"),
    ("model_overloaded", "The model is currently overloaded. Please retry."),
]


# =============================================================================
# Simulation Classes
# =============================================================================

@dataclass
class SimulatedLLMResponse:
    """Represents a simulated LLM response with all metadata."""
    input_text: str
    output_text: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    latency_ms: float
    status: str  # "success" or "error"
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    temperature: float = 0.7
    finish_reason: str = "stop"
    latency_bucket: str = "normal"
    token_bucket: str = "medium"


@dataclass 
class SimulatedToolResult:
    """Represents a simulated tool execution result."""
    tool_name: str
    input_args: Dict[str, Any]
    output: Dict[str, Any]
    latency_ms: float
    status: str  # "success" or "error"
    error_type: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class SimulatedRetrieverResult:
    """Represents a simulated retriever result."""
    query: str
    documents: List[Dict[str, Any]]
    scores: List[float]
    latency_ms: float
    num_results: int
    quality: str  # "good", "low_relevance", "no_results"


# =============================================================================
# ID and Metadata Generators
# =============================================================================

def generate_session_id() -> str:
    """Generate a unique session ID."""
    return f"session-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


def generate_trace_id() -> str:
    """Generate a unique trace ID."""
    return f"trace-{uuid.uuid4().hex[:12]}"


def generate_user_id(segment: Optional[str] = None) -> str:
    """Generate a mock user ID with segment."""
    segment = segment or random.choice(USER_SEGMENTS)
    return f"user-{segment}-{uuid.uuid4().hex[:6]}"


def generate_request_id() -> str:
    """Generate a unique request ID."""
    return f"req-{uuid.uuid4().hex[:16]}"


def generate_tags(
    environment: Optional[str] = None,
    user_segment: Optional[str] = None,
    agent_version: Optional[str] = None,
    experiment_id: Optional[str] = None,
    include_feature_flags: bool = True,
    include_region: bool = True,
    custom_tags: Optional[Dict[str, str]] = None
) -> Dict[str, str]:
    """
    Generate a comprehensive set of tags for logging.
    
    This demonstrates a clean tagging strategy for production use.
    """
    tags = {
        "environment": environment or random.choice(ENVIRONMENTS),
        "user_segment": user_segment or random.choice(USER_SEGMENTS),
        "agent_version": agent_version or random.choice(AGENT_VERSIONS),
        "experiment_id": experiment_id or random.choice(EXPERIMENT_IDS),
        "timestamp": datetime.now().isoformat(),
    }
    
    if include_region:
        tags["region"] = random.choice(REGIONS)
    
    if include_feature_flags:
        for flag, values in FEATURE_FLAGS.items():
            tags[f"ff_{flag}"] = str(random.choice(values)).lower()
    
    if custom_tags:
        tags.update(custom_tags)
    
    return tags


def generate_metadata(
    latency_bucket: str = "normal",
    token_bucket: str = "medium",
    quality_score: Optional[float] = None,
    cost_estimate: Optional[float] = None,
    cache_hit: bool = False,
    retry_count: int = 0,
    custom_metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Generate comprehensive metadata for spans.
    """
    metadata = {
        "latency_bucket": latency_bucket,
        "token_bucket": token_bucket,
        "cache_hit": cache_hit,
        "retry_count": retry_count,
    }
    
    if quality_score is not None:
        metadata["quality_score"] = quality_score
    else:
        metadata["quality_score"] = round(random.uniform(0.6, 1.0), 2)
    
    if cost_estimate is not None:
        metadata["cost_estimate_usd"] = cost_estimate
    
    if custom_metadata:
        metadata.update(custom_metadata)
    
    return metadata


# =============================================================================
# Simulation Functions
# =============================================================================

def simulate_latency(bucket: str = "normal", actual_sleep: bool = False) -> Tuple[float, str]:
    """
    Simulate latency based on bucket.
    Returns (latency_ms, bucket_name)
    """
    if bucket == "random":
        bucket = random.choices(
            list(LATENCY_BUCKETS.keys()),
            weights=[0.3, 0.4, 0.15, 0.1, 0.05]  # Weighted towards normal
        )[0]
    
    min_ms, max_ms = LATENCY_BUCKETS.get(bucket, (200, 800))
    latency_ms = random.uniform(min_ms, max_ms)
    
    if actual_sleep:
        time.sleep(latency_ms / 1000)
    
    return latency_ms, bucket


def simulate_token_counts(bucket: str = "medium") -> Tuple[int, int, int, str]:
    """
    Simulate token counts based on bucket.
    Returns (input_tokens, output_tokens, total_tokens, bucket_name)
    """
    if bucket == "random":
        bucket = random.choices(
            list(TOKEN_BUCKETS.keys()),
            weights=[0.1, 0.3, 0.35, 0.2, 0.05]  # Weighted towards small/medium
        )[0]
    
    min_tokens, max_tokens = TOKEN_BUCKETS.get(bucket, (200, 500))
    
    input_tokens = random.randint(min_tokens // 2, max_tokens)
    output_tokens = random.randint(min_tokens // 4, max_tokens // 2)
    total_tokens = input_tokens + output_tokens
    
    return input_tokens, output_tokens, total_tokens, bucket


def simulate_error(error_rate: float = 0.1) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Simulate an error condition.
    Returns (is_error, error_type, error_message)
    """
    if random.random() < error_rate:
        error_type, error_message = random.choice(ERROR_TYPES)
        return True, error_type, error_message
    return False, None, None


def simulate_llm_call(
    question: Optional[str] = None,
    model: str = "gpt-4o-mini",
    latency_bucket: str = "random",
    token_bucket: str = "random",
    error_rate: float = 0.1,
    use_long_input: bool = False,
    actual_sleep: bool = False
) -> SimulatedLLMResponse:
    """
    Simulate a complete LLM call with realistic characteristics.
    """
    # Select input
    if question is None:
        if use_long_input or random.random() < 0.1:
            question = random.choice(SAMPLE_LONG_QUESTIONS)
        else:
            question = random.choice(SAMPLE_QUESTIONS)
    
    # Check for error
    is_error, error_type, error_message = simulate_error(error_rate)
    
    if is_error:
        # Simulate failed call
        latency_ms, lat_bucket = simulate_latency("slow" if error_type == "timeout" else "fast", actual_sleep)
        return SimulatedLLMResponse(
            input_text=question,
            output_text="",
            model=model,
            input_tokens=0,
            output_tokens=0,
            total_tokens=0,
            latency_ms=latency_ms,
            status="error",
            error_type=error_type,
            error_message=error_message,
            finish_reason="error",
            latency_bucket=lat_bucket,
            token_bucket="none",
        )
    
    # Successful call
    latency_ms, lat_bucket = simulate_latency(latency_bucket, actual_sleep)
    input_tokens, output_tokens, total_tokens, tok_bucket = simulate_token_counts(token_bucket)
    
    # Select response based on token budget
    if tok_bucket in ["large", "very_large"]:
        output_text = random.choice(SAMPLE_LONG_RESPONSES)
    else:
        output_text = random.choice(SAMPLE_RESPONSES)
    
    return SimulatedLLMResponse(
        input_text=question,
        output_text=output_text,
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        latency_ms=latency_ms,
        status="success",
        temperature=random.choice([0.0, 0.3, 0.7, 1.0]),
        finish_reason=random.choices(
            ["stop", "length", "content_filter"],
            weights=[0.9, 0.08, 0.02]
        )[0],
        latency_bucket=lat_bucket,
        token_bucket=tok_bucket,
    )


def simulate_tool_call(
    tool_name: str,
    input_args: Optional[Dict[str, Any]] = None,
    error_rate: float = 0.15,
    actual_sleep: bool = False
) -> SimulatedToolResult:
    """
    Simulate a tool execution.
    """
    # Default args based on tool
    if input_args is None:
        if tool_name == "search_web":
            input_args = {"query": random.choice(SAMPLE_QUESTIONS)}
        elif tool_name == "get_weather":
            input_args = {"location": random.choice(["New York", "London", "Tokyo", "Paris"])}
        elif tool_name == "calculate":
            input_args = {"expression": random.choice(["15 * 7", "100 / 4", "2 ** 10"])}
        else:
            input_args = {"input": "default"}
    
    # Check for error
    is_error, error_type, error_message = simulate_error(error_rate)
    
    latency_ms = random.uniform(50, 500)
    if actual_sleep:
        time.sleep(latency_ms / 1000)
    
    if is_error:
        return SimulatedToolResult(
            tool_name=tool_name,
            input_args=input_args,
            output={"error": error_message},
            latency_ms=latency_ms,
            status="error",
            error_type=error_type,
            error_message=error_message,
        )
    
    # Generate mock output
    if tool_name == "search_web":
        output = {
            "results": [{"title": f"Result {i}", "url": f"https://example.com/{i}"} for i in range(3)],
            "total": random.randint(100, 10000)
        }
    elif tool_name == "get_weather":
        output = {
            "temperature": random.randint(40, 90),
            "condition": random.choice(["Sunny", "Cloudy", "Rainy"]),
            "humidity": random.randint(30, 80)
        }
    elif tool_name == "calculate":
        output = {"result": eval(input_args.get("expression", "0"), {"__builtins__": {}})}
    else:
        output = {"status": "completed"}
    
    return SimulatedToolResult(
        tool_name=tool_name,
        input_args=input_args,
        output=output,
        latency_ms=latency_ms,
        status="success",
    )


def simulate_retrieval(
    query: str,
    num_documents: int = 3,
    quality: str = "random",
    actual_sleep: bool = False
) -> SimulatedRetrieverResult:
    """
    Simulate a document retrieval operation.
    """
    latency_ms = random.uniform(100, 800)
    if actual_sleep:
        time.sleep(latency_ms / 1000)
    
    if quality == "random":
        quality = random.choices(
            ["good", "low_relevance", "no_results"],
            weights=[0.7, 0.2, 0.1]
        )[0]
    
    if quality == "no_results":
        return SimulatedRetrieverResult(
            query=query,
            documents=[],
            scores=[],
            latency_ms=latency_ms,
            num_results=0,
            quality=quality,
        )
    
    if quality == "low_relevance":
        num_docs = random.randint(1, 2)
        docs = random.sample(SAMPLE_DOCUMENTS, min(num_docs, len(SAMPLE_DOCUMENTS)))
        scores = [round(random.uniform(0.3, 0.5), 2) for _ in docs]
    else:
        num_docs = random.randint(2, num_documents)
        docs = random.sample(SAMPLE_DOCUMENTS, min(num_docs, len(SAMPLE_DOCUMENTS)))
        scores = [round(random.uniform(0.7, 0.95), 2) for _ in docs]
    
    return SimulatedRetrieverResult(
        query=query,
        documents=docs,
        scores=scores,
        latency_ms=latency_ms,
        num_results=len(docs),
        quality=quality,
    )


# =============================================================================
# Cost Estimation
# =============================================================================

# Approximate costs per 1K tokens (as of 2024)
MODEL_COSTS = {
    "gpt-4o": {"input": 0.005, "output": 0.015},
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "gpt-4-turbo": {"input": 0.01, "output": 0.03},
    "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate the cost of an LLM call in USD."""
    costs = MODEL_COSTS.get(model, MODEL_COSTS["gpt-4o-mini"])
    input_cost = (input_tokens / 1000) * costs["input"]
    output_cost = (output_tokens / 1000) * costs["output"]
    return round(input_cost + output_cost, 6)


# =============================================================================
# Printing Utilities
# =============================================================================

def print_run_summary(results: List[Dict[str, Any]], title: str = "Run Summary"):
    """Print a summary of run results."""
    print(f"\n{'='*70}")
    print(f"📊 {title}")
    print(f"{'='*70}")
    
    total = len(results)
    successes = sum(1 for r in results if r.get("status") == "success")
    errors = total - successes
    
    print(f"Total runs: {total}")
    print(f"  ✅ Success: {successes} ({100*successes/total:.1f}%)")
    print(f"  ❌ Errors:  {errors} ({100*errors/total:.1f}%)")
    
    # Latency stats
    latencies = [r.get("latency_ms", 0) for r in results if r.get("status") == "success"]
    if latencies:
        print(f"\n⏱️ Latency (successful calls):")
        print(f"  Min: {min(latencies):.0f}ms")
        print(f"  Max: {max(latencies):.0f}ms")
        print(f"  Avg: {sum(latencies)/len(latencies):.0f}ms")
    
    # Token stats
    tokens = [r.get("total_tokens", 0) for r in results if r.get("status") == "success"]
    if tokens:
        print(f"\n📝 Token usage:")
        print(f"  Total: {sum(tokens):,}")
        print(f"  Avg per call: {sum(tokens)/len(tokens):.0f}")
    
    # Error breakdown
    if errors > 0:
        print(f"\n⚠️ Error types:")
        error_types = {}
        for r in results:
            if r.get("status") == "error":
                et = r.get("error_type", "unknown")
                error_types[et] = error_types.get(et, 0) + 1
        for et, count in sorted(error_types.items(), key=lambda x: -x[1]):
            print(f"  - {et}: {count}")
    
    print(f"{'='*70}\n")


if __name__ == "__main__":
    # Quick test of utilities
    print("Testing logging utilities...")
    
    # Test tag generation
    print("\n1. Sample tags:")
    tags = generate_tags()
    for k, v in tags.items():
        print(f"  {k}: {v}")
    
    # Test LLM simulation
    print("\n2. Simulated LLM calls:")
    for i in range(3):
        result = simulate_llm_call(error_rate=0.3)
        print(f"  Call {i+1}: {result.status}, {result.latency_ms:.0f}ms, {result.total_tokens} tokens")
    
    # Test tool simulation
    print("\n3. Simulated tool calls:")
    for tool in ["search_web", "get_weather", "calculate"]:
        result = simulate_tool_call(tool)
        print(f"  {tool}: {result.status}")
    
    # Test retrieval simulation
    print("\n4. Simulated retrievals:")
    for _ in range(3):
        result = simulate_retrieval("test query")
        print(f"  Quality: {result.quality}, Docs: {result.num_results}")
    
    print("\n✓ All utilities working correctly!")
