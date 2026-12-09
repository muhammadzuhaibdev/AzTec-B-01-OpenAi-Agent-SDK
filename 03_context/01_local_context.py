import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool
from dataclasses import dataclass
from agents import RunContextWrapper

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


@dataclass
class StudentContext:
    student_id: int
    name: str
    course: str

@function_tool
def get_my_profile(wrapper: RunContextWrapper[StudentContext]) -> str:
    """Goal: Read the current student's profile from local context.
    Arguments: None; profile values are supplied by the Python application.
    Returns: Student ID, name, and course."""
    print(wrapper.context)
    student = wrapper.context
    return f"ID: {student.student_id}, Name: {student.name}, Course: {student.course}"

agent = Agent[StudentContext](
    name="Student Profile Agent",
    instructions="Use get_my_profile when asked about the current student's profile.",
    model= OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[get_my_profile],
)
student_info = StudentContext(101, "Ali", "Agentic AI")

query = input("Ask about your profile: ")

result = Runner.run_sync(agent, query, context=student_info)

print(result.final_output)