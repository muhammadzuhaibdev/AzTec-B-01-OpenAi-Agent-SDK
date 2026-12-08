import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool
from dataclasses import dataclass
from pymongo import MongoClient
from pymongo.errors import PyMongoError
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
class DatabaseContext:
    mongo_client: MongoClient
    database_name: str
    collection_name: str

@function_tool
def find_student(ctx: RunContextWrapper[DatabaseContext], name: str) -> str:
    """Goal: Find a student record using the database connection in local context.
    Arguments: name is the student's name to search.
    Returns: Matching student name/course, or not found/error message."""
    
    db_context = ctx.context
    
    try:
        collection = db_context.mongo_client[db_context.database_name][db_context.collection_name]
    
        record = collection.find_one(
            {"name": {"$regex": f"^{name.strip()}$", "$options": "i"}},
            {"_id": 0, "name": 1, "course": 1},
        )
        if not record:
            return "Student not found."
        return f"Name: {record.get('name')}, Course: {record.get('course', 'Not listed')}"
    except PyMongoError:
        return "Database lookup failed. Check the database connection."

agent = Agent[DatabaseContext](
    name="MongoDB Student Lookup Agent",
    instructions="Use find_student to look up a student. Only report database results.",
    model= OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[find_student],
)

uri = os.getenv("MONGODB_URI")
if not uri:
    raise ValueError("Add MONGODB_URI to .env for this technical example.")

mongo_client = MongoClient(uri)
context = DatabaseContext(
    mongo_client=mongo_client,
    database_name=os.getenv("MONGODB_DATABASE", "student_management"),
    collection_name=os.getenv("MONGODB_COLLECTION", "students"),
)

try:
    mongo_client.admin.command("ping")
    query = input("Find student by name: ")
    result = Runner.run_sync(agent, query, context=context)
    print(result.final_output)

finally:
    mongo_client.close()