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


STUDENTS = [
    {"id": 1, "name": "Ali", "course": "Python"},
    {"id": 2, "name": "Sara", "course": "FastAPI"},
]


@function_tool
def register_student(name: str, course: str) -> str:
    """Register a new student in the demo student list.

    Goal:
        Add a student when the user clearly requests registration.

    Arguments:
        name: Student name. Required and cannot be blank.
        course: Course name. Required and cannot be blank.

    Returns:
        Success message with the new ID and details; or a validation/
        duplicate message when registration cannot be completed.
    """
    clean_name = name.strip()
    clean_course = course.strip()
    if not clean_name:
        return "Registration failed: student name is required."
    if not clean_course:
        return "Registration failed: course name is required."

    for student in STUDENTS:
        if (
            student["name"].casefold() == clean_name.casefold()
            and student["course"].casefold() == clean_course.casefold()
        ):
            return "This student is already registered in that course."

    new_id = max((s["id"] for s in STUDENTS), default=0) + 1
    STUDENTS.append({"id": new_id, "name": clean_name, "course": clean_course})
    return (
        f"Registration successful. ID: {new_id}, "
        f"Name: {clean_name}, Course: {clean_course}."
    )


agent = Agent(
    name="Institute Registration Agent",
    instructions=(
        "Only call register_student when the user clearly asks to register. "
        "Ask for missing required details; do not invent them."
    ),
    model = OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[register_student],
)

result = Runner.run_sync(agent,"Register Hamza in the Agentic AI course.")
print(result.final_output)