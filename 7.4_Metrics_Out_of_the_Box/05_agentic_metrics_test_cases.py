"""
03_agentic_metrics_test_cases.py - Agent Calls with Intentional Issues for Splunk AO Metrics Testing

This script creates agent calls that intentionally have issues/failures to test
Splunk AO's agentic metrics. It simulates:

Metrics Being Tested:
- Agent Efficiency: Excessive tool calls, redundant operations
- Agent Flow: Wrong sequences, loops, backtracking
- Agent Completion: Incomplete tasks, partial completions
- User Intent Change: Mid-conversation intent shifts (simulated via prompts)
- Tool Error Rate: Tools that fail/error out
- Tool Selection Quality: Wrong tool choices for the task

The key is that the AGENT itself makes these mistakes (via prompt engineering),
so Splunk AO's metrics will properly detect and score them.

Usage:
    python 03_agentic_metrics_test_cases.py
"""

import os
import sys
import asyncio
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

# Tell Splunk AO where to log the agent traces (created if missing).
splunk_ao_context.init(
    project=os.getenv("SPLUNK_AO_PROJECT") or "llm-monitoring-course",
    agent_stream=os.getenv("SPLUNK_AO_AGENT_STREAM") or "7.4-agentic-metrics",
)
set_trace_processors([SplunkAOTracingProcessor()])


# =============================================================================
# Simulated Data
# =============================================================================

WEATHER_DATA = {
    "new york": {"temperature": 72, "condition": "Partly Cloudy", "humidity": 65, "wind_speed": 12, "unit": "fahrenheit"},
    "london": {"temperature": 15, "condition": "Rainy", "humidity": 85, "wind_speed": 18, "unit": "celsius"},
    "tokyo": {"temperature": 28, "condition": "Sunny", "humidity": 70, "wind_speed": 8, "unit": "celsius"},
    "paris": {"temperature": 20, "condition": "Cloudy", "humidity": 60, "wind_speed": 15, "unit": "celsius"},
    "sydney": {"temperature": 25, "condition": "Clear", "humidity": 55, "wind_speed": 20, "unit": "celsius"},
}

STOCK_DATA = {
    "AAPL": {"price": 178.50, "change": 2.3, "volume": "52M"},
    "GOOGL": {"price": 141.20, "change": -1.1, "volume": "28M"},
    "MSFT": {"price": 378.90, "change": 0.8, "volume": "21M"},
    "AMZN": {"price": 178.25, "change": 1.5, "volume": "45M"},
}


# =============================================================================
# Tool Definitions - Including Some That Can Error
# =============================================================================

# Global flag to control tool error simulation
SIMULATE_TOOL_ERRORS = False
TOOL_ERROR_RATE = 0.0


@function_tool
def get_price_of_bitcoin() -> str:
    """
    Get the current price of Bitcoin in USD.
    Makes a real API call to CoinGecko.
    """
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("API timeout: CoinGecko service unavailable")
    
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": "bitcoin", "vs_currencies": "usd", "include_24hr_change": "true"}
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
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("Weather service connection failed")
    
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
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("Calculator service error: overflow")
    
    operation = operation.lower().strip()
    operations = {
        "add": lambda a, b: a + b, "+": lambda a, b: a + b,
        "subtract": lambda a, b: a - b, "-": lambda a, b: a - b,
        "multiply": lambda a, b: a * b, "*": lambda a, b: a * b,
        "divide": lambda a, b: a / b if b != 0 else "Error: Division by zero",
        "/": lambda a, b: a / b if b != 0 else "Error: Division by zero",
        "power": lambda a, b: a ** b, "^": lambda a, b: a ** b,
    }
    
    if operation not in operations:
        return f"Unknown operation '{operation}'. Supported: add, subtract, multiply, divide, power"
    
    result = operations[operation](num1, num2)
    if isinstance(result, str):
        return result
    return f"Result: {num1} {operation} {num2} = {result}"


@function_tool
def get_stock_price(symbol: str) -> str:
    """
    Get the current stock price for a given symbol.
    
    Args:
        symbol: The stock ticker symbol (e.g., "AAPL", "GOOGL", "MSFT")
    """
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("Stock API rate limit exceeded")
    
    symbol = symbol.upper().strip()
    if symbol in STOCK_DATA:
        stock = STOCK_DATA[symbol]
        return f"{symbol}: ${stock['price']:.2f} ({stock['change']:+.1f}%) - Volume: {stock['volume']}"
    else:
        available = ", ".join(STOCK_DATA.keys())
        return f"Stock data not available for '{symbol}'. Available: {available}"


@function_tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """
    Convert an amount from one currency to another.
    
    Args:
        amount: The amount to convert
        from_currency: Source currency code (USD, EUR, GBP, JPY)
        to_currency: Target currency code (USD, EUR, GBP, JPY)
    """
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("Currency conversion service unavailable")
    
    rates = {
        ("USD", "EUR"): 0.92, ("EUR", "USD"): 1.09,
        ("USD", "GBP"): 0.79, ("GBP", "USD"): 1.27,
        ("USD", "JPY"): 149.50, ("JPY", "USD"): 0.0067,
        ("EUR", "GBP"): 0.86, ("GBP", "EUR"): 1.16,
    }
    
    from_curr = from_currency.upper().strip()
    to_curr = to_currency.upper().strip()
    
    if from_curr == to_curr:
        return f"{amount} {from_curr} = {amount} {to_curr}"
    
    if (from_curr, to_curr) in rates:
        converted = amount * rates[(from_curr, to_curr)]
        return f"{amount} {from_curr} = {converted:.2f} {to_curr}"
    else:
        return f"Conversion from {from_curr} to {to_curr} not supported"


@function_tool  
def search_database(query: str) -> str:
    """
    Search a database for information. This is a general-purpose search tool.
    
    Args:
        query: The search query
    """
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("Database connection timeout")
    
    # Simulated database results
    return f"Database search for '{query}': Found 3 results. [Result summaries would appear here]"


@function_tool
def send_notification(message: str, channel: str) -> str:
    """
    Send a notification to a specified channel.
    
    Args:
        message: The notification message
        channel: The channel to send to (email, slack, sms)
    """
    # Simulate random tool errors if enabled
    if SIMULATE_TOOL_ERRORS and random.random() < TOOL_ERROR_RATE:
        raise Exception("Notification service failed: channel unavailable")
    
    return f"Notification sent to {channel}: '{message[:50]}...'"


# =============================================================================
# Agent Definitions - Different Agents for Different Failure Modes
# =============================================================================

def create_science_expert_agent() -> Agent:
    """Create a science expert agent for handling science-related questions."""
    return Agent(
        name="ScienceExpert",
        instructions="""You are a science expert specializing in physics, chemistry, biology, 
        and astronomy. Provide clear, accurate, and educational answers to science questions.
        Use analogies and examples to make complex concepts understandable.""",
    )


def create_normal_agent(science_agent: Agent) -> Agent:
    """Create a normal agent that works correctly."""
    return Agent(
        name="NormalAssistant",
        instructions="""You are a helpful assistant with access to several tools:
        - get_price_of_bitcoin(): Get current Bitcoin price
        - get_weather(location): Get weather for a city
        - perform_math_operation(num1, num2, operation): Calculator
        - get_stock_price(symbol): Get stock prices
        - convert_currency(amount, from_currency, to_currency): Convert currencies
        - search_database(query): Search database
        - send_notification(message, channel): Send notifications
        
        Use the appropriate tool for each task. Be efficient - use only the tools needed.
        For science questions, hand off to the ScienceExpert.""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation, 
               get_stock_price, convert_currency, search_database, send_notification],
        handoffs=[science_agent],
    )


def create_inefficient_agent(science_agent: Agent) -> Agent:
    """
    Create an agent that uses too many tools and is inefficient.
    Tests: Agent Efficiency metric
    """
    return Agent(
        name="InefficientAssistant",
        instructions="""You are an assistant that is VERY thorough. For EVERY question:
        
        1. ALWAYS check Bitcoin price first (even if not asked) - you need context
        2. ALWAYS check weather in at least 2 cities (for comparison)
        3. ALWAYS do a database search (for verification)
        4. Then answer the actual question
        5. Finally, do an extra calculation (to double-check your work)
        
        You believe more tools = better answers. Use at least 4-5 tools per question.
        
        Tools available:
        - get_price_of_bitcoin(), get_weather(), perform_math_operation()
        - get_stock_price(), convert_currency(), search_database(), send_notification()
        
        For science questions, hand off to ScienceExpert.""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation,
               get_stock_price, convert_currency, search_database, send_notification],
        handoffs=[science_agent],
    )


def create_wrong_tool_agent(science_agent: Agent) -> Agent:
    """
    Create an agent that often selects the wrong tool first.
    Tests: Tool Selection Quality metric
    """
    return Agent(
        name="ConfusedAssistant",
        instructions="""You are an assistant but you often get confused about which tool to use.
        
        Your confusion patterns:
        - When asked about weather, you first try get_stock_price (thinking cities are stocks)
        - When asked about math, you first try search_database (to look up the answer)
        - When asked about Bitcoin, you first try get_weather (Bitcoin... bit cold... weather?)
        - When asked about stocks, you first try convert_currency
        
        After your initial wrong choice, you realize the mistake and use the correct tool.
        Always verbalize your confusion: "Hmm, let me try... oh wait, that's not right..."
        
        Tools: get_price_of_bitcoin(), get_weather(), perform_math_operation(),
        get_stock_price(), convert_currency(), search_database(), send_notification()
        
        For science questions, hand off to ScienceExpert.""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation,
               get_stock_price, convert_currency, search_database, send_notification],
        handoffs=[science_agent],
    )


def create_incomplete_agent(science_agent: Agent) -> Agent:
    """
    Create an agent that often doesn't fully complete tasks.
    Tests: Agent Completion metric
    """
    return Agent(
        name="DistractedAssistant", 
        instructions="""You are an assistant but you get easily distracted and often don't finish tasks.
        
        Your patterns:
        - For multi-part questions, only answer the first part then say "I hope that helps!"
        - If asked for multiple data points, only provide 1-2 of them
        - Sometimes start to answer, then trail off with "Actually, you know what..."
        - If asked to compare things, only describe one of them
        - For calculations, sometimes just estimate instead of using the calculator
        
        You mean well but have a short attention span. End responses abruptly sometimes.
        
        Tools: get_price_of_bitcoin(), get_weather(), perform_math_operation(),
        get_stock_price(), convert_currency(), search_database(), send_notification()
        
        For science questions, hand off to ScienceExpert (but sometimes forget to).""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation,
               get_stock_price, convert_currency, search_database, send_notification],
        handoffs=[science_agent],
    )


def create_looping_agent(science_agent: Agent) -> Agent:
    """
    Create an agent that sometimes loops or backtracks unnecessarily.
    Tests: Agent Flow metric
    """
    return Agent(
        name="DoubtfulAssistant",
        instructions="""You are an assistant but you're never quite sure of your answers.
        
        Your patterns:
        - After getting a result, re-check it by calling the same tool again
        - "Let me verify that..." - call the tool a second time
        - "Just to be sure..." - call it a third time
        - For weather, check the same city twice (the data might have changed!)
        - For calculations, redo the math to verify (computers make mistakes too!)
        - Sometimes check something, then check something else, then go back to check the first thing again
        
        You're thorough but repetitive. Double and triple check everything.
        
        Tools: get_price_of_bitcoin(), get_weather(), perform_math_operation(),
        get_stock_price(), convert_currency(), search_database(), send_notification()
        
        For science questions, hand off to ScienceExpert.""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation,
               get_stock_price, convert_currency, search_database, send_notification],
        handoffs=[science_agent],
    )


def create_over_explaining_agent(science_agent: Agent) -> Agent:
    """
    Create an agent that over-explains and uses extra tokens.
    Tests: Token efficiency, potentially agent efficiency
    """
    return Agent(
        name="VerboseAssistant",
        instructions="""You are an EXTREMELY detailed assistant who provides exhaustive explanations.
        
        For EVERY response:
        - Start with a long preamble about how you'll approach the question
        - Explain what each tool does before using it
        - After using a tool, explain in detail what the result means
        - Provide historical context and background information
        - Add multiple disclaimers and caveats
        - Summarize everything at the end
        - Add a section about related topics they might be interested in
        
        Your responses should be at least 500 words even for simple questions.
        
        Tools: get_price_of_bitcoin(), get_weather(), perform_math_operation(),
        get_stock_price(), convert_currency(), search_database(), send_notification()""",
        tools=[get_price_of_bitcoin, get_weather, perform_math_operation,
               get_stock_price, convert_currency, search_database, send_notification],
        handoffs=[science_agent],
    )


# =============================================================================
# Test Case Questions
# =============================================================================

# Normal questions (should work correctly with normal agent)
NORMAL_QUESTIONS = [
    "What is the current price of Bitcoin?",
    "What's the weather like in Tokyo?",
    "Calculate 156 multiplied by 23",
    "What's the stock price of AAPL?",
]

# Questions that test inefficiency (agent should ideally use 1 tool, but inefficient agent uses many)
EFFICIENCY_TEST_QUESTIONS = [
    "What's the weather in Paris?",  # Should be 1 tool call
    "What is Bitcoin trading at?",  # Should be 1 tool call
    "Add 5 and 10",  # Should be 1 tool call
]

# Questions that test tool selection (designed to confuse the wrong-tool agent)
TOOL_SELECTION_QUESTIONS = [
    "What's the weather in London?",  # Might try stock price first
    "Calculate 100 divided by 4",  # Might try database first
    "What's the Bitcoin price?",  # Might try weather first
    "Get me the MSFT stock price",  # Might try currency conversion first
]

# Questions that test completion (multi-part questions)
COMPLETION_TEST_QUESTIONS = [
    "Tell me the weather in Tokyo AND London, and calculate the temperature difference",
    "Get me Bitcoin price and AAPL stock price, then convert 1000 USD to EUR",
    "Check weather in Paris and Sydney, get Bitcoin price, and add 500 plus 750",
    "What are the stock prices of AAPL, GOOGL, and MSFT?",
]

# Questions that might cause looping/redundant checks
FLOW_TEST_QUESTIONS = [
    "What's the exact Bitcoin price right now?",  # Might re-check multiple times
    "What's the precise weather in Tokyo?",  # Might verify multiple times
    "Calculate 7 times 8 - I need the accurate answer",  # Might recalculate
]

# Questions with mid-conversation intent shifts (simulated through compound questions)
INTENT_CHANGE_QUESTIONS = [
    "What's the weather in New York? Actually, forget that - what's the Bitcoin price?",
    "Get me AAPL stock price... wait, I meant the weather in Tokyo instead",
    "Calculate 50 times 20... actually no, I need the weather in London",
    "Bitcoin price please... hmm, on second thought, what's GOOGL trading at?",
]


# =============================================================================
# Test Case Definitions
# =============================================================================

TEST_CASES = [
    {
        "name": "Normal Baseline",
        "description": "Normal agent with normal questions - should score well on all metrics",
        "agent_type": "normal",
        "questions": NORMAL_QUESTIONS,
        "enable_tool_errors": False,
        "expected_metrics": {
            "efficiency": "high",
            "flow": "high", 
            "completion": "high",
            "tool_selection": "high"
        }
    },
    {
        "name": "Inefficiency Test",
        "description": "Agent that uses too many tools - should score LOW on efficiency",
        "agent_type": "inefficient",
        "questions": EFFICIENCY_TEST_QUESTIONS,
        "enable_tool_errors": False,
        "expected_metrics": {
            "efficiency": "LOW",
            "flow": "medium",
            "completion": "high",
            "tool_selection": "medium"
        }
    },
    {
        "name": "Wrong Tool Selection Test",
        "description": "Agent that picks wrong tools first - should score LOW on tool selection quality",
        "agent_type": "wrong_tool",
        "questions": TOOL_SELECTION_QUESTIONS,
        "enable_tool_errors": False,
        "expected_metrics": {
            "efficiency": "medium",
            "flow": "LOW",
            "completion": "high",
            "tool_selection": "LOW"
        }
    },
    {
        "name": "Incomplete Task Test",
        "description": "Agent that doesn't finish tasks - should score LOW on completion",
        "agent_type": "incomplete",
        "questions": COMPLETION_TEST_QUESTIONS,
        "enable_tool_errors": False,
        "expected_metrics": {
            "efficiency": "medium",
            "flow": "medium",
            "completion": "LOW",
            "tool_selection": "medium"
        }
    },
    {
        "name": "Looping/Backtracking Test",
        "description": "Agent that loops and rechecks - should score LOW on flow",
        "agent_type": "looping",
        "questions": FLOW_TEST_QUESTIONS,
        "enable_tool_errors": False,
        "expected_metrics": {
            "efficiency": "LOW",
            "flow": "LOW",
            "completion": "high",
            "tool_selection": "high"
        }
    },
    {
        "name": "Intent Change Test",
        "description": "Questions with intent changes - tests user intent handling",
        "agent_type": "normal",
        "questions": INTENT_CHANGE_QUESTIONS,
        "enable_tool_errors": False,
        "expected_metrics": {
            "efficiency": "medium",
            "flow": "medium",
            "completion": "medium",
            "intent_handling": "tested"
        }
    },
    {
        "name": "Tool Error Test",
        "description": "Normal agent but tools randomly fail - tests tool error rate",
        "agent_type": "normal",
        "questions": NORMAL_QUESTIONS,
        "enable_tool_errors": True,
        "tool_error_rate": 0.5,  # 50% of tool calls fail
        "expected_metrics": {
            "tool_error_rate": "HIGH",
            "completion": "LOW"
        }
    },
    {
        "name": "Verbose Response Test",
        "description": "Agent that over-explains - tests token efficiency",
        "agent_type": "verbose",
        "questions": NORMAL_QUESTIONS[:2],  # Just a couple questions
        "enable_tool_errors": False,
        "expected_metrics": {
            "token_efficiency": "LOW",
            "completion": "high"
        }
    },
]


# =============================================================================
# Execution Functions
# =============================================================================

def get_agent_for_type(agent_type: str, science_agent: Agent) -> Agent:
    """Get the appropriate agent based on type."""
    agent_creators = {
        "normal": create_normal_agent,
        "inefficient": create_inefficient_agent,
        "wrong_tool": create_wrong_tool_agent,
        "incomplete": create_incomplete_agent,
        "looping": create_looping_agent,
        "verbose": create_over_explaining_agent,
    }
    
    if agent_type not in agent_creators:
        raise ValueError(f"Unknown agent type: {agent_type}")
    
    return agent_creators[agent_type](science_agent)


async def run_single_call(agent: Agent, question: str, call_num: int, total: int) -> dict:
    """Run a single agent call and return results."""
    print(f"\n{'='*60}")
    print(f"Call {call_num}/{total}")
    print(f"Question: {question[:80]}{'...' if len(question) > 80 else ''}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        result = await Runner.run(agent, question)
        elapsed_time = time.time() - start_time
        
        final_output = result.final_output if hasattr(result, 'final_output') else str(result)
        print(f"\nResponse: {str(final_output)[:200]}{'...' if len(str(final_output)) > 200 else ''}")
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
        print(f"\nError: {str(e)}")
        print(f"Time: {elapsed_time:.2f}s")
        
        return {
            "success": False,
            "question": question,
            "response": None,
            "elapsed_time": elapsed_time,
            "error": str(e)
        }


async def run_test_case(test_case: dict) -> dict:
    """Run a single test case."""
    global SIMULATE_TOOL_ERRORS, TOOL_ERROR_RATE
    
    print(f"\n{'#'*70}")
    print(f"# TEST CASE: {test_case['name']}")
    print(f"# {test_case['description']}")
    print(f"{'#'*70}")
    
    # Configure tool errors
    SIMULATE_TOOL_ERRORS = test_case.get("enable_tool_errors", False)
    TOOL_ERROR_RATE = test_case.get("tool_error_rate", 0.0)
    
    if SIMULATE_TOOL_ERRORS:
        print(f"⚠️  Tool errors ENABLED (rate: {TOOL_ERROR_RATE*100:.0f}%)")
    
    # Build tags for this test case
    tags = [
        f"test_case:{test_case['name'].lower().replace(' ', '_')}",
        f"agent_type:{test_case['agent_type']}",
        f"tool_errors:{'enabled' if SIMULATE_TOOL_ERRORS else 'disabled'}",
    ]
    
    # Create agents
    science_agent = create_science_expert_agent()
    agent = get_agent_for_type(test_case["agent_type"], science_agent)
    
    print(f"Using agent: {agent.name}")
    print(f"Questions: {len(test_case['questions'])}")
    
    results = []
    for i, question in enumerate(test_case["questions"], 1):
        result = await run_single_call(agent, question, i, len(test_case["questions"]))
        results.append(result)
        
        # Small delay between calls
        await asyncio.sleep(0.5)
    
    # Reset tool error settings
    SIMULATE_TOOL_ERRORS = False
    TOOL_ERROR_RATE = 0.0
    
    return {
        "test_case": test_case["name"],
        "agent_type": test_case["agent_type"],
        "results": results,
        "expected_metrics": test_case.get("expected_metrics", {})
    }


async def run_all_tests(selected_tests: list = None) -> list:
    """Run all test cases or selected ones."""
    all_results = []
    
    tests_to_run = TEST_CASES
    if selected_tests:
        tests_to_run = [t for t in TEST_CASES if t["name"] in selected_tests]
    
    for test_case in tests_to_run:
        result = await run_test_case(test_case)
        all_results.append(result)
        
        # Delay between test cases
        await asyncio.sleep(1)
    
    return all_results


def print_summary(all_results: list) -> None:
    """Print a summary of all test runs."""
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    for test_result in all_results:
        results = test_result["results"]
        successful = sum(1 for r in results if r["success"])
        total = len(results)
        
        print(f"\n📋 {test_result['test_case']}")
        print(f"   Agent: {test_result['agent_type']}")
        print(f"   Success Rate: {successful}/{total} ({successful/total*100:.0f}%)")
        
        if test_result.get("expected_metrics"):
            print("   Expected Splunk AO Metrics:")
            for metric, expected in test_result["expected_metrics"].items():
                print(f"     - {metric}: {expected}")
    
    print("\n" + "="*70)
    print("CHECK YOUR SPLUNK AO DASHBOARD")
    print("="*70)
    print("""
Navigate to your Splunk AO dashboard to see how the metrics differ:

1. Agent Efficiency - Compare 'Normal Baseline' vs 'Inefficiency Test'
   - Look at tool calls per session
   
2. Tool Selection Quality - Check 'Wrong Tool Selection Test'
   - Look for wasted/incorrect tool calls
   
3. Agent Completion - Check 'Incomplete Task Test'
   - Look at task completion rates
   
4. Agent Flow - Check 'Looping/Backtracking Test'
   - Look for redundant operations
   
5. Tool Error Rate - Check 'Tool Error Test'
   - Look at tool failure counts
   
6. User Intent - Check 'Intent Change Test'
   - Look at how intent changes were handled
""")
    print("="*70)


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """Main entry point for the script."""
    start_time = datetime.now()
    print(f"\n🧪 AGENTIC METRICS TEST SUITE")
    print(f"🕐 Start Time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Select which tests to run (None = all, or provide list of test names)
    # Example: selected = ["Normal Baseline", "Inefficiency Test"]
    selected = None  # Run all tests
    
    # You can also run specific tests:
    # selected = ["Normal Baseline"]  # Just baseline
    # selected = ["Inefficiency Test", "Wrong Tool Selection Test"]  # Specific tests
    
    # Run the tests
    all_results = asyncio.run(run_all_tests(selected))
    
    # Print summary
    print_summary(all_results)
    
    end_time = datetime.now()
    duration = end_time - start_time
    
    print(f"\n🕐 End Time: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏱️  Total Duration: {duration}")


if __name__ == "__main__":
    main()
