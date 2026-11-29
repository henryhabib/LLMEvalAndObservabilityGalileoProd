"""
Splunk AO Environment Setup Script

This script demonstrates:
1. Connecting to Splunk AO
2. Creating a SplunkAOLogger object
3. Creating a Session, Trace, and Span
"""

import os
import time
import uuid
from dotenv import load_dotenv
from openai import OpenAI
from splunk_ao import SplunkAOLogger


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return f"session_{uuid.uuid4().hex[:8]}"


def main():
    # ========================================
    # Step 1: Load Environment Variables
    # ========================================
    load_dotenv()
    
    print("=" * 50)
    print("Splunk AO Environment Setup")
    print("=" * 50)
    
    print("\n📋 Environment check:")
    print(f"  OPENAI_API_KEY: {'✓ Set' if os.getenv('OPENAI_API_KEY') else '✗ Missing'}")
    print(f"  SPLUNK_AO_PROJECT: {(os.getenv('SPLUNK_AO_PROJECT') or 'Not set')}")
    print(f"  SPLUNK_AO_AGENT_STREAM: {(os.getenv('SPLUNK_AO_AGENT_STREAM') or 'Not set')}")

    # Splunk Agent Observability supports two deployment types. Set ONE of:
    #   On-premises / standalone: SPLUNK_AO_API_KEY + SPLUNK_AO_CONSOLE_URL
    #   Splunk Observability Cloud: SPLUNK_AO_REALM + SPLUNK_AO_O11Y_TOKEN
    standalone = [v for v in ("SPLUNK_AO_API_KEY", "SPLUNK_AO_CONSOLE_URL") if os.getenv(v)]
    o11y = [v for v in ("SPLUNK_AO_REALM", "SPLUNK_AO_O11Y_TOKEN") if os.getenv(v)]
    if standalone and o11y:
        raise SystemExit(
            f"✗ Both on-prem ({', '.join(standalone)}) and Observability Cloud "
            f"({', '.join(o11y)}) variables are set. Keep only one set in your .env."
        )
    if o11y:
        print(f"  Deployment: Splunk Observability Cloud ({', '.join(o11y)} set)")
    elif standalone:
        print(f"  Deployment: on-premises / standalone ({', '.join(standalone)} set)")
    else:
        raise SystemExit(
            "✗ No Splunk AO credentials found. Set SPLUNK_AO_API_KEY + SPLUNK_AO_CONSOLE_URL, "
            "or SPLUNK_AO_REALM + SPLUNK_AO_O11Y_TOKEN (see .env.example)."
        )

    # ========================================
    # Step 2: Initialize OpenAI Client
    # ========================================
    openai_client = OpenAI()
    print("\n✓ OpenAI client initialized")
    
    # ========================================
    # Step 3: Initialize Splunk AO Logger
    # ========================================
    logger = SplunkAOLogger(
        project=(os.getenv("SPLUNK_AO_PROJECT") or "llm-monitoring-course"),
        agent_stream=(os.getenv("SPLUNK_AO_AGENT_STREAM") or "environment-setup")
    )
    print("✓ SplunkAOLogger initialized")
    
    # ========================================
    # Step 4: Start a Session
    # ========================================
    session_id = generate_session_id()
    logger.start_session(name=session_id)
    print(f"\n📝 Session started: {session_id}")
    
    # ========================================
    # Step 5: Start a Trace
    # ========================================
    question = "What is Splunk AO in the context of LLM observability?"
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
    # Step 8: Flush Logs to Splunk AO
    # ========================================
    # The SDK exports spans with OpenTelemetry in the background.
    # terminate() drains the queue and shuts the exporter down, which is
    # what a short-lived script should do before exiting.
    logger.terminate()
    print("✓ Logs flushed to Splunk AO")
    
    # ========================================
    # Summary
    # ========================================
    print("\n" + "=" * 50)
    print("✅ Environment Setup Complete!")
    print("=" * 50)
    print(f"\n📊 Check your Splunk AO dashboard:")
    print(f"   Project: {(os.getenv('SPLUNK_AO_PROJECT') or 'llm-monitoring-course')}")
    print(f"   Agent Stream: {(os.getenv('SPLUNK_AO_AGENT_STREAM') or 'environment-setup')}")
    print(f"   Session ID: {session_id}")


if __name__ == "__main__":
    main()
