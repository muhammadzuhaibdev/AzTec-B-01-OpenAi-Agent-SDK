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
class SupportContext:
    customer_name: str
    ticket_code: str
    status: str
    permitted_categories: tuple[str, ...]

@function_tool
def read_ticket(ctx: RunContextWrapper[SupportContext]) -> str:
    """Goal: Read the ticket assigned to the current customer.
    Arguments: None; ticket data is in local context.
    Returns: Ticket code and status."""
    
    c = ctx.context
    
    return f"Customer {c.customer_name}: ticket {c.ticket_code} is {c.status}."

@function_tool
def check_category(ctx: RunContextWrapper[SupportContext], category: str) -> str:
    """Goal: Check whether this demo support desk handles a category.
    Arguments: category to check.
    Returns: Supported or unsupported result."""
    
    allowed = [item.casefold() for item in ctx.context.permitted_categories]
    
    return (f"{category} is supported." if category.casefold() in allowed
            else f"{category} is not covered by this demo support desk.")

agent = Agent[SupportContext](
    name="Support Desk Agent",
    instructions="Use tools for ticket details and support-category checks. Do not invent ticket status.",
    model= OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[read_ticket, check_category],
)

context = SupportContext(
    customer_name="Ayesha", ticket_code="AZ-318", status="In Progress",
    permitted_categories=("course access", "login", "payment receipt"),
)

query = input("Support question: ")

result = Runner.run_sync(agent, query, context=context)

print(result.final_output)