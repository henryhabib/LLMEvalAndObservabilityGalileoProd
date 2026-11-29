"""
04_real_agent_calls.py - Real Agent Calls with OpenAI Agents SDK

This script creates a real LLM-powered agent using the OpenAI Agents SDK
with Splunk AO tracing. It includes:

Tools:
- get_price_of_bitcoin(): Real API call to CoinGecko
- get_weather(location): Returns weather from simulated JSON data
- perform_math_operation(num1, num2, operation): Basic calculator

Handoffs:
- ScienceExpert agent for science-related questions

Simulation capabilities:
- Long latency responses
- LLM call errors
- Tool execution errors
- Token count outliers (via longer questions)

Usage:
    python 04_real_agent_calls.py --num-calls 10
    python 04_real_agent_calls.py --num-calls 5 --error-rate 0.2 --slow-rate 0.1
    python 04_real_agent_calls.py --num-calls 3 --tool-error-rate 0.3
"""

import os
import sys
import asyncio
import argparse
import random
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Splunk AO imports
from splunk_ao import splunk_ao_context
from splunk_ao.handlers.openai_agents import SplunkAOTracingProcessor

# OpenAI Agents SDK imports
from agents import Agent, Runner, function_tool, set_trace_processors





# =============================================================================
# Simulated Weather Data
# =============================================================================

WEATHER_DATA = {
    "new york": {
        "temperature": 72,
        "condition": "Partly Cloudy",
        "humidity": 65,
        "wind_speed": 12,
        "unit": "fahrenheit"
    },
    "london": {
        "temperature": 15,
        "condition": "Rainy",
        "humidity": 85,
        "wind_speed": 18,
        "unit": "celsius"
    },
    "tokyo": {
        "temperature": 28,
        "condition": "Sunny",
        "humidity": 70,
        "wind_speed": 8,
        "unit": "celsius"
    },
    "paris": {
        "temperature": 20,
        "condition": "Cloudy",
        "humidity": 60,
        "wind_speed": 15,
        "unit": "celsius"
    },
    "sydney": {
        "temperature": 25,
        "condition": "Clear",
        "humidity": 55,
        "wind_speed": 20,
        "unit": "celsius"
    },
    "dubai": {
        "temperature": 42,
        "condition": "Hot and Sunny",
        "humidity": 30,
        "wind_speed": 10,
        "unit": "celsius"
    },
    "moscow": {
        "temperature": -5,
        "condition": "Snowing",
        "humidity": 80,
        "wind_speed": 25,
        "unit": "celsius"
    },
    "mumbai": {
        "temperature": 32,
        "condition": "Humid",
        "humidity": 90,
        "wind_speed": 5,
        "unit": "celsius"
    }
}


# =============================================================================
# Tool Definitions
# =============================================================================

@function_tool
def get_price_of_bitcoin() -> str:
    """
    Get the current price of Bitcoin in USD.
    Makes a real API call to CoinGecko.
    """
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": "bitcoin",
            "vs_currencies": "usd",
            "include_24hr_change": "true"
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        price = data["bitcoin"]["usd"]
        change_24h = data["bitcoin"].get("usd_24h_change", 0)
        
        return f"Bitcoin is currently trading at ${price:,.2f} USD (24h change: {change_24h:+.2f}%)"
    except requests.RequestException as e:
        return f"Error fetching Bitcoin price: {str(e)}"


@function_tool
def get_weather(location: str) -> str:
    """
    Get the current weather for a given location.
    
    Args:
        location: The city name to get weather for (e.g., "New York", "London", "Tokyo")
    """
    # Normalize location name
    location_key = location.lower().strip()
    
    if location_key in WEATHER_DATA:
        weather = WEATHER_DATA[location_key]
        unit_symbol = "°F" if weather["unit"] == "fahrenheit" else "°C"
        return (
            f"Weather in {location.title()}:\n"
            f"  Temperature: {weather['temperature']}{unit_symbol}\n"
            f"  Condition: {weather['condition']}\n"
            f"  Humidity: {weather['humidity']}%\n"
            f"  Wind Speed: {weather['wind_speed']} mph"
        )
    else:
        available = ", ".join([loc.title() for loc in WEATHER_DATA.keys()])
        return f"Weather data not available for '{location}'. Available locations: {available}"


@function_tool
def perform_math_operation(num1: float, num2: float, operation: str) -> str:
    """
    Perform a mathematical operation on two numbers.
    
    Args:
        num1: The first number
        num2: The second number  
        operation: The operation to perform (add, subtract, multiply, divide, power)
    """
    operation = operation.lower().strip()
    
    operations = {
        "add": lambda a, b: a + b,
        "subtract": lambda a, b: a - b,
        "multiply": lambda a, b: a * b,
        "divide": lambda a, b: a / b if b != 0 else "Error: Division by zero",
        "power": lambda a, b: a ** b,
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
        "/": lambda a, b: a / b if b != 0 else "Error: Division by zero",
        "^": lambda a, b: a ** b,
    }
    
    if operation not in operations:
        return f"Unknown operation '{operation}'. Supported: add, subtract, multiply, divide, power"
    
    result = operations[operation](num1, num2)
    
    if isinstance(result, str):  # Error message
        return result
    
    return f"Result: {num1} {operation} {num2} = {result}"


# =============================================================================
# Agent Definitions
# =============================================================================

def create_science_expert_agent() -> Agent:
    """Create a science expert agent for handling science-related questions."""
    return Agent(
        name="ScienceExpert",
        instructions="""You are a science expert specializing in physics, chemistry, biology, 
        and astronomy. Provide clear, accurate, and educational answers to science questions.
        Use analogies and examples to make complex concepts understandable.""",
    )


def create_main_agent(science_agent: Agent) -> Agent:
    """Create the main agent with tools and handoffs."""
    return Agent(
        name="MainAssistant",
        instructions="""You are a helpful assistant with access to several tools:

1. get_price_of_bitcoin(): Use this to get the current Bitcoin price
2. get_weather(location): Use this to get weather for a city
3. perform_math_operation(num1, num2, operation): Use this for calculations

For science-related questions (physics, chemistry, biology, astronomy), 
hand off to the ScienceExpert.

Always use the appropriate tool when relevant to the user's question.
Be concise but informative in your responses.""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation],
        handoffs=[science_agent],
    )


# =============================================================================
# Sample Questions
# =============================================================================

# Single-tool questions (90% of calls) - each uses exactly ONE tool or ONE handoff
SINGLE_TOOL_QUESTIONS = [
    # Bitcoin only (1 tool)
    "What is the current price of Bitcoin?",
    "How much is Bitcoin trading for right now?",
    "Can you check the Bitcoin price for me?",
    
    # Weather only (1 tool)
    "What's the weather like in Tokyo?",
    "Tell me the weather in London",
    "What's the temperature in New York?",
    "Is it hot in Dubai right now?",
    "How's the weather in Paris today?",
    "What's it like outside in Sydney?",
    
    # Math only (1 tool)
    "What is 156 multiplied by 23?",
    "Calculate 1000 divided by 8",
    "What's 2 to the power of 10?",
    "Add 567 and 892 for me",
    "What's 45 minus 17?",
    
    # Science handoff only (1 handoff)
    "Why is the sky blue?",
    "How do black holes form?",
    "What causes lightning?",
    "Explain photosynthesis briefly",
    "What is gravity?",
    "How do magnets work?",
]

# Multi-tool questions (10% of calls) - uses multiple tools or handoffs
MULTI_TOOL_QUESTIONS = [
    # Bitcoin + Math (2 tools)
    "What's the current Bitcoin price, and if I have 2.5 Bitcoin, what's that worth in USD?",
    
    # Weather + Weather (2 tool calls)
    "Compare the weather in Tokyo and London for me.",
    
    # Bitcoin + Weather + Math (3 tools)
    "Get me the Bitcoin price, check the weather in New York, and calculate 500 times 12.",
    
    # Science + Math (handoff + tool)
    "Explain what pi is in mathematics, then calculate pi times 100.",
]


# =============================================================================
# Agent Execution
# =============================================================================

async def run_single_agent_call(
    agent: Agent,
    question: str,
    call_number: int,
    total_calls: int
) -> dict:
    """
    Run a single agent call and return results.
    
    Args:
        agent: The agent to run
        question: The question to ask
        call_number: Current call number (1-indexed)
        total_calls: Total number of calls
        
    Returns:
        Dictionary with call results
    """
    print(f"\n{'='*60}")
    print(f"Call {call_number}/{total_calls}")
    print(f"Question: {question[:100]}{'...' if len(question) > 100 else ''}")
    print(f"{'='*60}")

    start_time = time.time()
    
    try:
        # Run the agent
        result = await Runner.run(agent, question)
        
        elapsed_time = time.time() - start_time
        
        # Extract the final output
        final_output = result.final_output if hasattr(result, 'final_output') else str(result)
        
        print(f"\nResponse: {final_output[:200]}{'...' if len(str(final_output)) > 200 else ''}")
        print(f"Time: {elapsed_time:.2f}s")
        
        return {
            "success": True,
            "question": question,
            "response": final_output,
            "elapsed_time": elapsed_time,
            "error": None
        }
        
    except Exception as e:
        elapsed_time = time.time() - start_time
        error_msg = str(e)
        
        print(f"\nError: {error_msg}")
        print(f"Time: {elapsed_time:.2f}s")
        
        return {
            "success": False,
            "question": question,
            "response": None,
            "elapsed_time": elapsed_time,
            "error": error_msg
        }


async def run_agent_calls(
    num_calls: int,
    multi_tool_rate: float = 0.1,
    spread_minutes: float = 0
) -> list:
    """
    Run multiple agent calls with Splunk AO tracing.
    
    Args:
        num_calls: Number of calls to make
        multi_tool_rate: Rate of multi-tool questions (default 0.1 = 10%)
        spread_minutes: If > 0, spread calls over this many minutes
        
    Returns:
        List of call results
    """
    # Set up Splunk AO tracing
    # Tell Splunk AO where to log the agent traces (created if missing).
    splunk_ao_context.init(
        project=os.getenv("SPLUNK_AO_PROJECT") or "llm-monitoring-course",
        agent_stream=os.getenv("SPLUNK_AO_AGENT_STREAM") or "6.3-real-agent-calls",
    )
    set_trace_processors([SplunkAOTracingProcessor()])
    
    # Create agents
    science_agent = create_science_expert_agent()
    main_agent = create_main_agent(science_agent)
    
    results = []
    
    # Calculate delay between calls if spreading
    delay_between_calls = 0
    if spread_minutes > 0 and num_calls > 1:
        delay_between_calls = (spread_minutes * 60) / (num_calls - 1)
    
    for i in range(num_calls):
        # 10% of calls use multi-tool questions, 90% use single-tool
        if random.random() < multi_tool_rate:
            question = random.choice(MULTI_TOOL_QUESTIONS)
        else:
            question = random.choice(SINGLE_TOOL_QUESTIONS)
        
        # Run the call
        result = await run_single_agent_call(
            agent=main_agent,
            question=question,
            call_number=i + 1,
            total_calls=num_calls
        )
        results.append(result)
        
        # Add delay if spreading calls
        if delay_between_calls > 0 and i < num_calls - 1:
            # Add some randomness (0.5x to 1.5x the average delay)
            actual_delay = delay_between_calls * random.uniform(0.5, 1.5)
            print(f"\nWaiting {actual_delay:.1f}s before next call...")
            await asyncio.sleep(actual_delay)
    
    return results


def print_summary(results: list) -> None:
    """Print a summary of all agent calls."""
    print("\n" + "="*60)
    print("RUN SUMMARY")
    print("="*60)
    
    successful = sum(1 for r in results if r["success"])
    failed = len(results) - successful
    total_time = sum(r["elapsed_time"] for r in results)
    avg_time = total_time / len(results) if results else 0
    
    print(f"Total Calls: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(successful/len(results)*100):.1f}%")
    print(f"Total Time: {total_time:.2f}s")
    print(f"Average Time: {avg_time:.2f}s")
    
    if failed > 0:
        print("\nErrors encountered:")
        for i, r in enumerate(results, 1):
            if not r["success"]:
                print(f"  Call {i}: {r['error']}")
    
    print("\n" + "="*60)
    print("Check your Splunk AO dashboard to explore:")
    print("  - Session → Trace → Span navigation")
    print("  - Tool execution spans")
    print("  - Agent handoff visualization")
    print("  - Latency distributions")
    print("="*60)


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """Main entry point for the script."""
    start_time = datetime.now()
    print(f"\n🕐 Start Time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run agent calls
    results = asyncio.run(
        run_agent_calls(
            num_calls=5,
            multi_tool_rate=0.2,  
            spread_minutes=0
        )
    )
    
    # Print summary
    print_summary(results)
    
    end_time = datetime.now()
    duration = end_time - start_time
    
    print(f"\n🕐 End Time: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏱️  Total Duration: {duration}")


if __name__ == "__main__":
    main()
