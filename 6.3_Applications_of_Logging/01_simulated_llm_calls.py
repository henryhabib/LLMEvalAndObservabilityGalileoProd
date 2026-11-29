"""
01_simulated_llm_calls.py - Simulated LLM Calls (No API)

This script generates N simulated LLM calls and logs them to Splunk AO
WITHOUT making actual API calls. This is useful for:

1. Generating diverse log data quickly
2. Testing dashboard features without API costs
3. Creating specific scenarios (errors, latency spikes, etc.)

The simulated data includes:
- Varied latency (fast, normal, slow, very_slow, timeout)
- Different token counts (tiny, small, medium, large, very_large)
- Error conditions (API errors, rate limits, timeouts)

Usage:
    python 01_simulated_llm_calls.py --runs 20
    python 01_simulated_llm_calls.py --runs 10 --error-rate 0.3
"""

import os
import json
import time
import random
import argparse
from datetime import datetime
from dotenv import load_dotenv

from splunk_ao import SplunkAOLogger
from splunk_ao import splunk_ao_context

from logging_utils import (
    simulate_llm_call,
    generate_session_id,
    print_run_summary,
)

# Load environment variables
load_dotenv()


def run_simulated_llm_calls(
    num_runs: int = 10,
    error_rate: float = 0.15,
    spread_minutes: float = 0,
    agent_stream: str = None,
    verbose: bool = True
) -> list:
    """
    Run N simulated LLM calls and log them to Splunk AO.
    
    Args:
        num_runs: Number of simulated calls to make
        error_rate: Probability of simulating an error (0.0 to 1.0)
        spread_minutes: If > 0, spread calls randomly over this many minutes
        agent_stream: Optional custom agent stream name
        verbose: Whether to print progress
    
    Returns:
        List of result dictionaries
    """
    # Initialize Splunk AO logger
    # Configure the shared context logger, so every get_logger_instance()
    # call below logs to this Project and Agent Stream.
    splunk_ao_context.init(
        project=(os.getenv("SPLUNK_AO_PROJECT") or "llm-monitoring-course"),
        agent_stream=agent_stream or (os.getenv("SPLUNK_AO_AGENT_STREAM") or "6.3-simulated-llm-calls")
    )
    logger = splunk_ao_context.get_logger_instance()
    
    if verbose:
        print(f"\n🚀 Starting {num_runs} simulated LLM calls")
        print(f"   Project: {(os.getenv('SPLUNK_AO_PROJECT') or 'llm-monitoring-course')}")
        print(f"   Agent Stream: {agent_stream or (os.getenv('SPLUNK_AO_AGENT_STREAM') or '6.3-simulated-llm-calls')}")
        print(f"   Error Rate: {error_rate*100:.0f}%")
        if spread_minutes > 0:
            print(f"   Spread Over: {spread_minutes} minutes")
        print("=" * 60)
    
    results = []
    
    for i in range(num_runs):
        # Generate varied scenarios
        use_long_input = i % 7 == 0  # Every 7th call uses long input
        
        # Determine if this should be an outlier case
        # Every 5th call: very high tokens (outlier)
        # Every 6th call: very long latency (outlier)
        if i % 5 == 4:  # Calls 5, 10, 15, 20... have outlier token counts
            latency_bucket = "random"
            token_bucket = "very_large"
            outlier_type = "high_tokens"
        elif i % 6 == 5:  # Calls 6, 12, 18... have very long latency
            latency_bucket = "timeout"  # 5-10 seconds
            token_bucket = "random"
            outlier_type = "high_latency"
        else:
            latency_bucket = "random"
            token_bucket = "random"
            outlier_type = None
        
        # Simulate the LLM call
        sim_result = simulate_llm_call(
            question=None,  # Random selection
            model="gpt-4o-mini",
            latency_bucket=latency_bucket,
            token_bucket=token_bucket,
            error_rate=error_rate,
            use_long_input=use_long_input or outlier_type == "high_tokens",
            actual_sleep=True  # Actually sleep to simulate real timing
        )
        
        # Start a session for this call
        logger = splunk_ao_context.get_logger_instance()
        logger.start_session("Simulated Examples")

        logger.start_trace(
            input=sim_result.input_text,  # The input to this trace
            name="answer_question"  # A descriptive name for the trace
        )
        
        # Log the LLM span and handle errors
        if sim_result.status == "success":
            logger.add_llm_span(
                input=sim_result.input_text,
                output=sim_result.output_text,
                model=sim_result.model,
                tools=None,
                name="simulated_llm_call",
                duration_ns=int(sim_result.latency_ms * 1_000_000),
                num_input_tokens=sim_result.input_tokens,
                num_output_tokens=sim_result.output_tokens,
                total_tokens=sim_result.total_tokens,
                temperature=sim_result.temperature,
                status_code=200,
            )
            logger.conclude(output=sim_result.output_text, status_code=200)
            status_emoji = "✅"
        else:
            # For API failures to show in Splunk AO dashboard:
            # Use HTTP-style status codes (4xx/5xx) on BOTH the span AND the trace
            # The dashboard's "API Failures" metric counts traces with status_code >= 400
            error_output = json.dumps({
                "error": sim_result.error_type,
                "message": sim_result.error_message
            })
            logger.add_llm_span(
                input=sim_result.input_text,
                output=error_output,
                model=sim_result.model,
                name="simulated_llm_call",
                duration_ns=int(sim_result.latency_ms * 1_000_000),
                num_input_tokens=0,
                num_output_tokens=0,
                total_tokens=0,
                status_code=500,  # HTTP 500 error on the span
            )
            # Conclude with HTTP-style error code (500) to trigger "API Failures" metric
            logger.conclude(
                output=error_output,
                status_code=500  # HTTP 500 error on the trace
            )
            status_emoji = "❌"
        
        logger.flush()
        
        # Store result for summary
        result = {
            "call_number": i + 1,
            "status": sim_result.status,
            "latency_ms": sim_result.latency_ms,
            "latency_bucket": sim_result.latency_bucket,
            "total_tokens": sim_result.total_tokens,
            "token_bucket": sim_result.token_bucket,
            "error_type": sim_result.error_type,
            "model": sim_result.model,
        }
        results.append(result)
        
        if verbose:
            print(f"{status_emoji} Call {i+1:3d}/{num_runs}: "
                  f"{sim_result.latency_bucket:10s} | "
                  f"{sim_result.token_bucket:10s} | "
                  f"{sim_result.latency_ms:6.0f}ms | "
                  f"{sim_result.total_tokens:5d} tokens | "
                  f"{sim_result.status}")
        
        # Add random delay if spreading calls over time
        if spread_minutes > 0 and i < num_runs - 1:
            # Calculate average delay to spread calls evenly, then add randomness
            avg_delay_seconds = (spread_minutes * 60) / num_runs
            # Random delay between 0.5x and 1.5x the average
            delay_seconds = random.uniform(avg_delay_seconds * 0.5, avg_delay_seconds * 1.5)
            if verbose:
                print(f"   ⏳ Waiting {delay_seconds:.1f}s before next call...")
            time.sleep(delay_seconds)
    
    # Flush logs
    logger.flush()
    
    if verbose:
        print(f"\n✓ Logs flushed to Splunk AO")
        print_run_summary(results, "Simulated LLM Calls Summary")
    
    return results


def main():
    start_time = datetime.now()
    print(f"\n🕐 Start Time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = run_simulated_llm_calls(
        num_runs=1000,
        spread_minutes=10
    )
    
    end_time = datetime.now()
    duration = end_time - start_time
    
    # Calculate summary statistics
    successful = sum(1 for r in results if r["status"] == "success")
    failed = len(results) - successful
    total_tokens = sum(r["total_tokens"] for r in results)
    total_latency_ms = sum(r["latency_ms"] for r in results)
    avg_latency_ms = total_latency_ms / len(results) if results else 0
    avg_tokens = total_tokens / len(results) if results else 0
    
    print("\n" + "=" * 60)
    print("📊 EXECUTION SUMMARY")
    print("=" * 60)
    print(f"🕐 Start Time:    {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🕐 End Time:      {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏱️  Duration:      {duration}")
    print("-" * 60)
    print(f"📈 Total Calls:   {len(results)}")
    print(f"✅ Successful:    {successful} ({successful/len(results)*100:.1f}%)")
    print(f"❌ Failed:        {failed} ({failed/len(results)*100:.1f}%)")
    print("-" * 60)
    print(f"🔢 Total Tokens:  {total_tokens:,}")
    print(f"📊 Avg Tokens:    {avg_tokens:.1f}")
    print(f"⚡ Avg Latency:   {avg_latency_ms:.1f}ms")
    print("=" * 60)
    print(f"\n🎉 Generated {len(results)} simulated LLM call logs!")
    print("📊 Open your Splunk AO dashboard to explore the data.")


if __name__ == "__main__":
    main()
