"""
Galileo Environment Setup Script

This script demonstrates:
1. Connecting to Galileo
2. Creating a GalileoLogger object
3. Creating a Session, Trace, and Span
"""

import os
import time
import uuid
from dotenv import load_dotenv
from openai import OpenAI
from galileo import GalileoLogger


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return f"session_{uuid.uuid4().hex[:8]}"


def main():
    # ========================================
    # Step 1: Load Environment Variables
    # ========================================
    load_dotenv()
    
    print("=" * 50)
    print("Galileo Environment Setup")
    print("=" * 50)
    
    print("\n📋 Environment check:")
    print(f"  OPENAI_API_KEY: {'✓ Set' if os.getenv('OPENAI_API_KEY') else '✗ Missing'}")
    print(f"  GALILEO_API_KEY: {'✓ Set' if os.getenv('GALILEO_API_KEY') else '✗ Missing'}")
    print(f"  GALILEO_PROJECT: {os.getenv('GALILEO_PROJECT', 'Not set')}")
    print(f"  GALILEO_LOG_STREAM: {os.getenv('GALILEO_LOG_STREAM', 'Not set')}")
    
    # ========================================
    # Step 2: Initialize OpenAI Client
    # ========================================
    openai_client = OpenAI()
    print("\n✓ OpenAI client initialized")
    
    # ========================================
    # Step 3: Initialize Galileo Logger
    # ========================================
    logger = GalileoLogger(
        project=os.getenv("GALILEO_PROJECT", "llm-monitoring-course"),
        log_stream=os.getenv("GALILEO_LOG_STREAM", "environment-setup")
    )
    print("✓ GalileoLogger initialized")
    
    # ========================================
    # Step 4: Start a Session
    # ========================================
    session_id = generate_session_id()
    logger.start_session(session_id=session_id)
    print(f"\n📝 Session started: {session_id}")
    
    # ========================================
    # Step 5: Start a Trace
    # ========================================
    question = "What is Galileo in the context of LLM observability?"
    logger.start_trace(
        input=question,
        name="setup_test_trace"
    )
    print(f"✓ Trace started for question: '{question}'")
    
    # ========================================
    # Step 6: Make LLM Call and Add Span
    # ========================================
    start_time = time.time()
    
    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant. Be concise."},
            {"role": "user", "content": question}
        ]
    )
    
    latency_ms = (time.time() - start_time) * 1000
    answer = response.choices[0].message.content
    
    print(f"\n💬 Response received ({latency_ms:.2f}ms):")
    print(f"   {answer[:200]}..." if len(answer) > 200 else f"   {answer}")
    
    # Add the LLM span to the trace
    logger.add_llm_span(
        input=question,
        output=answer,
        model="gpt-4o-mini",
        name="llm-call",
        duration_ns=int(latency_ms * 1_000_000),
        metadata={"temperature": "0.7"},
        tags=["setup-test"],
        num_input_tokens=response.usage.prompt_tokens,
        num_output_tokens=response.usage.completion_tokens,
        total_tokens=response.usage.total_tokens,
        temperature=0.7,
        status_code=200
    )
    print("✓ LLM span added to trace")
    
    # ========================================
    # Step 7: Conclude the Trace
    # ========================================
    logger.conclude(
        output=answer,
        status_code=0  # 0 = success
    )
    print("✓ Trace concluded")
    
    # ========================================
    # Step 8: Flush Logs to Galileo
    # ========================================
    logger.flush()
    print("✓ Logs flushed to Galileo")
    
    # ========================================
    # Summary
    # ========================================
    print("\n" + "=" * 50)
    print("✅ Environment Setup Complete!")
    print("=" * 50)
    print(f"\n📊 Check your Galileo dashboard:")
    print(f"   Project: {os.getenv('GALILEO_PROJECT', 'llm-monitoring-course')}")
    print(f"   Log Stream: {os.getenv('GALILEO_LOG_STREAM', 'environment-setup')}")
    print(f"   Session ID: {session_id}")


if __name__ == "__main__":
    main()
