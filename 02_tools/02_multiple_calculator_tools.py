import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


@function_tool
def add_numbers(a: float, b: float) -> float:
    """
    Goal: Perform addition.
    Arguments:
        a: First number.
        b: Second number.
    Returns: The sum of a and b.
    """
    
    print("Add Number Tool Called")
    
    return a + b


@function_tool
def subtract_numbers(a: float, b: float) -> float:
    """
    Goal: Perform subtraction (a minus b).
    Arguments:
        a: Number to subtract from.
        b: Number to subtract.
    Returns: The result of a minus b.
    """
    
    print("Subtract Number Tool Called")
    return a - b


@function_tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers.

    Goal: Perform multiplication.
    Arguments:
        a: First factor.
        b: Second factor.
    Returns: The product of a and b.
    """
    print("Multiply Number Tool Called")
    return a * b


@function_tool
def divide_numbers(a: float, b: float) -> str:
    """Divide the first number by the second.

    Goal: Perform division.
    Arguments:
        a: Dividend (the number being divided).
        b: Divisor (must not be zero).
    Returns: Quotient as text, or a clear message if b is zero.
    """
    print("Divide Number Tool Called")
    if b == 0:
        return "Cannot divide by zero."
    return str(a / b)


agent = Agent(
    name="Math Agent",
    instructions=(
        "Choose the appropriate tool for each calculation. "
        "For multiple operations, use the previous tool result as needed. "
        "Do not invent calculation results."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite", openai_client=client),
    tools=[add_numbers, subtract_numbers, multiply_numbers, divide_numbers],
)

userQuery = input("Enter your math query: ")

result = Runner.run_sync(agent, userQuery)
print(result.final_output)