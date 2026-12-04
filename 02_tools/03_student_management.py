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


STUDENTS = [
    {"id": 1, "name": "Ali", "course": "Python", "marks": 85},
    {"id": 2, "name": "Ahmed", "course": "Agentic AI", "marks": 92},
    {"id": 3, "name": "Sara", "course": "FastAPI", "marks": 78},
]


@function_tool
def get_student_by_name(name: str) -> str:
    """
    Goal:
        Retrieve one student's record when asked about a particular student.

    Arguments:
        name: Student name to search for. Matching ignores letter case.

    Returns:
        Student ID, name, course, and marks; or 'Student not found.'
    """
    cleaned = name.strip().casefold()
    if not cleaned:
        return "Please provide a student name."

    for student in STUDENTS:
        if student["name"].casefold() == cleaned:
            return (
                f"ID: {student['id']}, Name: {student['name']}, "
                f"Course: {student['course']}, Marks: {student['marks']}"
            )
    return "Student not found."


@function_tool
def get_all_students() -> str:
    """
    Goal:
        Return the complete student list when requested.

    Arguments:
        None. This tool does not require input.

    Returns:
        A readable list of all students, or 'No students found.'
    """
    if not STUDENTS:
        return "No students found."
    return "\\n".join(
        f"ID: {s['id']}, Name: {s['name']}, Course: {s['course']}, Marks: {s['marks']}"
        for s in STUDENTS
    )


agent = Agent(
    name="Student Management Agent",
    instructions=(
        "Use get_student_by_name for a particular student. "
        "Use get_all_students when the user asks for everyone. "
        "Only report information returned by the tools."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite", openai_client=client),
    tools=[get_student_by_name, get_all_students],
)

while True:
    userQuery = input("Enter your student query: ")
    result = Runner.run_sync(agent, userQuery) 
    print(result.final_output)