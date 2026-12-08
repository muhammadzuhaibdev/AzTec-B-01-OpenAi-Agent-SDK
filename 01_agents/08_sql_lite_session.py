import os
import asyncio
from dotenv import load_dotenv
load_dotenv()
from openai import AsyncOpenAI, BadRequestError
from agents import (Agent,Runner,OpenAIChatCompletionsModel,SQLiteSession)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


agent = Agent(
    name="Student Assistant",
    instructions="""You are a helpful Student Assistant. Answer students' questions clearly. Use conversation history to understand previous messages and follow-up questions.""",
    model=OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
)

session = SQLiteSession("student_101","student_history.db")

while True:
    query = input("Enter your query here: ")

    if query.lower() == "exit":
        print("Conversation ended.")
        asyncio.run(session.clear_session())
        break

    try:
        result = Runner.run_sync(agent,query,session=session)
        print("Agent:", result.final_output)
    except BadRequestError as e:
        print("API Error:", e)
        print("Details:", e.response.text)