import asyncio
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from openai.types.responses import ResponseTextDeltaEvent
from agents import Agent, OpenAIChatCompletionsModel, Runner

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")


client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

# Create Agent
agent = Agent(
    name="Assistant", 
    instructions="You are a helpful AI assistant.", 
    model=OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite", openai_client=client)
)


async def main():
    query = input("Enter the query:")
    result = Runner.run_streamed(agent, input=query)
    
    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            print(event.data.delta, end="", flush=True)


asyncio.run(main())   