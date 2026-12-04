import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

@function_tool
def add_numbers(a: float, b: float) -> float:
    """
    Goal: Calculate the sum when the user asks for addition.

    Arguments:
        a: First number to add.
        b: Second number to add.

    Returns: The numeric sum of a and b.
    """
    
    print("Add nUmber tool Call")
    return a + b


agent = Agent(
    name="Calculator Agent",
    instructions="Use add_numbers for addition questions. Explain the result.",
    model=OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[add_numbers],
)

userQuery = input("Enter your query: ")

result = Runner.run_sync(agent,userQuery)
print(result.final_output)