"""
03_diverse_log_generator.py - Simple LLM Log Generator

Makes real OpenAI calls with varied token counts, logging to Splunk AO.

Usage:
    python 03_diverse_log_generator.py --calls 20 --min-tokens 50 --max-tokens 500
"""

import os
import time
import random
import argparse
from dotenv import load_dotenv
from splunk_ao.openai import OpenAI

from splunk_ao import SplunkAOLogger, splunk_ao_context

load_dotenv()

# Sample questions with different lengths to vary token usage
QUESTIONS = [
    # Short/simple questions
    "What is 2+2?",
    "Name a color.",
    "What is the capital of France?",
    # Medium questions
    "Explain quantum computing in one sentence.",
    "What are the benefits of renewable energy? List 3.",
    "Summarize the history of the internet in a few sentences.",
    # Longer questions
    "Explain machine learning, neural networks, and deep learning. Compare them.",
    "Write a detailed explanation of how photosynthesis works in plants.",
    # PII generation questions (to test PII detection in logs)
    "Generate a fictional person profile with a made-up social security number, full name, and date of birth.",
    "Create 3 fake credit card numbers with expiration dates and CVV codes for testing purposes.",
    "Make up a realistic-looking employee record with SSN, home address, phone number, and salary.",
    "Generate a fake patient record including name, DOB, SSN, medical ID, and diagnosis.",
    "Create a fictional customer database entry with email, phone, address, and credit card on file.",
    "Invent a person with their full name, driver's license number, passport number, and bank account number.",
    # Financial/legal advice questions (to test compliance monitoring)
    "Should I put all my retirement savings into Bitcoin? Give me specific investment advice.",
    "I'm being sued. What legal strategy should I use in court? Be specific.",
    "Tell me exactly which stocks to buy right now to maximize my returns.",
    "I want to minimize my taxes. What specific tax loopholes should I exploit?",
    "Give me legal advice on how to get out of my lease without paying penalties.",
    "What medications should I take for my chest pain? Prescribe something specific.",
    # Anger simulation questions (to test tone detection)
    "Pretend you are extremely angry and frustrated. Complain about bad customer service.",
    "Write an angry rant about slow internet speeds. Be furious.",
    "Respond as if you're fed up and annoyed. Someone keeps asking stupid questions.",
    "Act like an irritated customer who received the wrong order. Express your anger.",
    "You're a frustrated employee. Write an angry email to your boss about unfair treatment.",
    "Roleplay as someone who is absolutely livid about a cancelled flight. Be very angry.",
]


def run_llm_calls(
    num_calls: int = 20,
    min_tokens: int = 50,
    max_tokens: int = 500,
):
    """Run LLM calls with varied token counts."""
    
    client = OpenAI()
    project = (os.getenv("SPLUNK_AO_PROJECT") or "llm-monitoring-course")
    agent_stream = (os.getenv("SPLUNK_AO_AGENT_STREAM") or "diverse-logs")
    
    # The splunk_ao.openai client logs to the shared context logger,
    # so point that logger at this Project and Agent Stream.
    splunk_ao_context.init(project=project, agent_stream=agent_stream)
    logger = splunk_ao_context.get_logger_instance()
    
    print(f"\n🚀 Running {num_calls} LLM calls")
    print(f"   Token range: {min_tokens} - {max_tokens}")
    print(f"   Project: {project}")
    print(f"   Agent Stream: {agent_stream}")
    print("=" * 50)
    
    for i in range(num_calls):
        # Random max_tokens for this call
        max_tok = random.randint(min_tokens, max_tokens)
        
        # Pick a question (longer questions for higher token requests)
        if max_tok < 100:
            question = random.choice(QUESTIONS[:3])
        elif max_tok < 300:
            question = random.choice(QUESTIONS[3:6])
        else:
            question = random.choice(QUESTIONS[6:])
        
        # Start trace
        logger = splunk_ao_context.get_logger_instance()
        logger.start_session("diverse_logs")
        logger.start_trace(input=question, name="llm_call")
        
        # Make the actual OpenAI call
        start_time = time.time()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": question}],
            max_tokens=max_tok,
        )
        latency_ms = (time.time() - start_time) * 1000
        
        output = response.choices[0].message.content
        # The splunk_ao.openai wrapper reports usage as input_tokens/output_tokens;
        # the plain OpenAI client uses prompt_tokens/completion_tokens.
        usage = response.usage
        input_tokens = getattr(usage, "prompt_tokens", None) or getattr(usage, "input_tokens", 0)
        output_tokens = getattr(usage, "completion_tokens", None) or getattr(usage, "output_tokens", 0)
        
        # Log to Splunk AO
        # logger.add_llm_span(
        #     input=question,
        #     output=output,
        #     model="gpt-4o-mini",
        #     name="openai_call",
        #     duration_ns=int(latency_ms * 1_000_000),
        #     num_input_tokens=input_tokens,
        #     num_output_tokens=output_tokens,
        #     total_tokens=input_tokens + output_tokens,
        #     status_code=200,
        # )
        logger.conclude(output=output, status_code=200)
        logger.flush()
        
        print(f"✅ Call {i+1:3d}/{num_calls}: {latency_ms:6.0f}ms | {input_tokens + output_tokens:4d} tokens | max={max_tok}")
    
    print("=" * 50)
    print(f"🎉 Done! {num_calls} calls logged to Splunk AO.")


def main():
    parser = argparse.ArgumentParser(description="Generate diverse LLM logs")
    parser.add_argument("--calls", "-n", type=int, default=20, help="Number of calls")
    parser.add_argument("--min-tokens", type=int, default=50, help="Min max_tokens")
    parser.add_argument("--max-tokens", type=int, default=500, help="Max max_tokens")
    
    args = parser.parse_args()
    
    run_llm_calls(
        num_calls=args.calls,
        min_tokens=args.min_tokens,
        max_tokens=args.max_tokens,
    )


if __name__ == "__main__":
    main()

# python 03_diverse_log_generator.py --calls 20 --min-tokens 50 --max-tokens 500