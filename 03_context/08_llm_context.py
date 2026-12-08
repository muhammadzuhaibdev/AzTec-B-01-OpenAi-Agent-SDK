import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
MODEL = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",
    openai_client=client,
)

from agents import SQLiteSession

agent = Agent(
    name="Conversation Memory Tutor",
    instructions="Use the earlier messages in this conversation when answering. Do not invent details the user has not shared.",
    model=MODEL,
)
session = SQLiteSession("context_management_class_demo")

while True:
    query = input("You (type exit to stop): ")
    if query.strip().lower() == "exit":
        break
    result = Runner.run_sync(agent, query, session=session)
    print("Agent:", result.final_output)
