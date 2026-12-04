import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    FunctionTool,
    RunContextWrapper,
)

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


from typing import Any

from pydantic import BaseModel, Field


class AdditionArguments(BaseModel):
    a: float = Field(description="The first number to add.")
    b: float = Field(description="The second number to add.")


async def execute_addition(ctx: RunContextWrapper[Any], args: str) -> str:
    """Execute addition using validated JSON arguments.

    Goal:
        Parse and validate tool arguments, then add the supplied numbers.

    Arguments:
        ctx: Run context supplied by the Agents SDK.
        args: JSON string containing a and b.

    Returns:
        The calculated sum as a string for the Agent.
    """
    parsed = AdditionArguments.model_validate_json(args)
    return str(parsed.a + parsed.b)


addition_tool = FunctionTool(
    name="add_numbers_manual",
    description="Add two numbers when the user requests addition.",
    params_json_schema=AdditionArguments.model_json_schema(),
    on_invoke_tool=execute_addition,
)

agent = Agent(
    name="Manual FunctionTool Agent",
    instructions="Use the addition tool when the user asks to add numbers.",
    model=OpenAIChatCompletionsModel(
        model="gemini-3.5-flash-lite", openai_client=client
    ),
    tools=[addition_tool],
)

result = Runner.run_sync(agent, "Add 125 and 75.")
print(result.final_output)
